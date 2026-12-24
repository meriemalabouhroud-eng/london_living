import calendar
from datetime import date, timedelta
from accounts.decorators import role_required
from accounts.utils import log_action
from dashboard.notifications import notify
from django.shortcuts import render, redirect
from django.utils import timezone
from applications.models import Student
from .forms import AgreementForm, VersionForm, RightToRentForm, PaymentForm, AllocationForm
from .models import (Agreement, AgreementVersion, Invoice, PaymentDue,
                     Payment, PaymentAllocation, Receipt)
from .forms import DepositForm
from .models import SecurityDeposit, DepositTransaction
AGREEMENT_ROLES = ("Accommodation Officer", "Residence Manager")
FINANCE_ROLES = ("Finance Officer", "Residence Manager")
VIEW_ROLES = ("Accommodation Officer", "Residence Manager", "Finance Officer")

def tell_student(student, message):
    # the student only gets a notification if he or she has a login
    if student.user:
        notify(student.user, message)


NEXT_STATUS = {"draft": "sent", "sent": "accepted", "accepted": "active", "active": "completed"}


# ---------- Agreements ----------

@role_required(*VIEW_ROLES)
def agreement_list(request):
    agreements = Agreement.objects.all()
    query = request.GET.get("search")
    if query:
        agreements = agreements.filter(ID_booking__student__last_name__contains=query)
    return render(request, "agreement_list.html", {"agreements": agreements})


@role_required(*AGREEMENT_ROLES)
def agreement_add(request):
    if request.method == "POST":
        form = AgreementForm(request.POST)
        if form.is_valid():
            agreement = form.save(commit=False)
            agreement.ID_room = agreement.ID_booking.room
            agreement.save()
            form.save_m2m()
            log_action(request, "create", agreement)
            return redirect("agreement_detail", pk=agreement.ID_agreement)
    else:
        form = AgreementForm()
    return render(request, "agreement_form.html", {"form": form})


@role_required(*VIEW_ROLES)
def agreement_detail(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    return render(request, "agreement_detail.html", {"agreement": agreement})


@role_required(*AGREEMENT_ROLES)
def agreement_next(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    version = agreement.versions.order_by("version_number").last()
    if request.method == "POST" and version and agreement.status in NEXT_STATUS:
        agreement.status = NEXT_STATUS[agreement.status]
        agreement.save()
        log_action(request, "update", agreement)
        if agreement.status == "sent":
            version.date_sent = timezone.localdate()
            version.save()
    return redirect("agreement_detail", pk=pk)


@role_required(*AGREEMENT_ROLES)
def agreement_cancel(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    if request.method == "POST" and agreement.status != "completed":
        agreement.status = "cancelled"
        agreement.save()
        log_action(request, "update", agreement)
        return redirect("agreement_list")
    return render(request, "agreement_cancel.html", {"agreement": agreement})


@role_required(*AGREEMENT_ROLES)
def agreement_edit(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    if agreement.status != "draft":
        return redirect("agreement_detail", pk=pk)
    if request.method == "POST":
        form = AgreementForm(request.POST, instance=agreement)
        if form.is_valid():
            agreement = form.save(commit=False)
            agreement.ID_room = agreement.ID_booking.room
            agreement.save()
            form.save_m2m()
            return redirect("agreement_detail", pk=pk)
    else:
        form = AgreementForm(instance=agreement)
    return render(request, "agreement_form.html", {"form": form})


@role_required(*AGREEMENT_ROLES)
def version_add(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    if agreement.status in ["completed", "cancelled"]:
        return redirect("agreement_detail", pk=pk)
    last = agreement.versions.order_by("version_number").last()
    if request.method == "POST":
        form = VersionForm(request.POST)
        if form.is_valid():
            version = form.save(commit=False)
            version.ID_agreement = agreement
            version.version_number = last.version_number + 1 if last else 1
            if agreement.status == "active":
                version.date_sent = timezone.localdate()
            elif agreement.status in ["sent", "accepted"]:
                agreement.status = "draft"
                agreement.save()
            version.save()
            log_action(request, "create", version)
            return redirect("agreement_detail", pk=pk)
    else:
        form = VersionForm()
    return render(request, "version_form.html", {"form": form, "agreement": agreement})


@role_required(*AGREEMENT_ROLES)
def version_edit(request, pk):
    version = AgreementVersion.objects.get(ID_version=pk)
    agreement = version.ID_agreement
    if agreement.status != "draft" or version.date_sent:
        return redirect("agreement_detail", pk=agreement.ID_agreement)
    if request.method == "POST":
        form = VersionForm(request.POST, instance=version)
        if form.is_valid():
            form.save()
            return redirect("agreement_detail", pk=agreement.ID_agreement)
    else:
        form = VersionForm(instance=version)
    return render(request, "version_form.html", {"form": form, "agreement": agreement})


@role_required(*AGREEMENT_ROLES)
def righttorent_add(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    if request.method == "POST":
        form = RightToRentForm(request.POST, request.FILES)
    else:
        form = RightToRentForm()
    ids = [agreement.ID_booking.student.pk] + [s.pk for s in agreement.occupants.all()]
    form.fields["ID_student"].queryset = Student.objects.filter(pk__in=ids)
    if request.method == "POST" and form.is_valid():
        check = form.save(commit=False)
        check.ID_agreement = agreement
        check.save()
        log_action(request, "create", check)
        return redirect("agreement_detail", pk=pk)
    return render(request, "righttorent_form.html", {"form": form, "agreement": agreement})


# ---------- Schedule and invoices ----------

def add_months(day, n):
    month = day.month - 1 + n
    year = day.year + month // 12
    month = month % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(day.day, last_day))


def generate_schedule(agreement, version):
    billed_until = None
    old_dues = PaymentDue.objects.filter(ID_version__ID_agreement=agreement, is_cancelled=False)
    for due in old_dues:
        if due.invoice_set.filter(is_cancelled=False).exists():
            if billed_until is None or due.period_end > billed_until:
                billed_until = due.period_end
        elif due.period_start >= version.start_date:
            due.is_cancelled = True
            due.save()

    start = version.start_date
    n = 0
    while start <= version.end_date:
        n += 1
        if version.billing_frequency == "weekly":
            next_start = version.start_date + timedelta(weeks=n)
        else:
            next_start = add_months(version.start_date, n)
        if billed_until is None or start > billed_until:
            PaymentDue.objects.create(
                ID_version=version,
                period_start=start,
                period_end=min(next_start - timedelta(days=1), version.end_date),
                due_date=start,
                amount=version.rent_amount,
            )
        start = next_start


@role_required(*FINANCE_ROLES)
def schedule(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    version = agreement.versions.order_by("version_number").last()
    can_generate = (version is not None and agreement.status in ["accepted", "active"]
                    and not version.dues.exists())
    if request.method == "POST" and can_generate:
        generate_schedule(agreement, version)
        log_action(request, "create", agreement)
        return redirect("schedule", pk=pk)
    dues = PaymentDue.objects.filter(ID_version__ID_agreement=agreement).order_by("period_start")
    for due in dues:
        due.invoice = due.invoice_set.filter(is_cancelled=False).first()
    return render(request, "schedule_list.html",
                  {"agreement": agreement, "dues": dues, "can_generate": can_generate})


@role_required(*FINANCE_ROLES)
def invoice_create(request, pk):
    due = PaymentDue.objects.get(ID_due=pk)
    agreement = due.ID_version.ID_agreement
    exists = due.invoice_set.filter(is_cancelled=False).exists()
    if request.method == "POST" and not due.is_cancelled and not exists:
        deposit = due.ID_version.deposit_amount
        invoice = Invoice.objects.create(
            number="INV-" + str(Invoice.objects.count() + 1).zfill(5),
            ID_due=due,
            ID_student=agreement.ID_booking.student,
            due_date=due.due_date,
            amount=due.amount,
            included_items=due.ID_version.included_services,
            separate_items="Security deposit: £" + str(deposit) if deposit else "",
        )
        log_action(request, "create", invoice)
        tell_student(invoice.ID_student, invoice.number + ": £" + str(invoice.amount) + " due on " + str(invoice.due_date))
    return redirect("schedule", pk=agreement.ID_agreement)


@role_required(*FINANCE_ROLES)
def invoice_list(request):
    invoices = Invoice.objects.all().order_by("due_date")
    student = request.GET.get("student")
    residence = request.GET.get("residence")
    date_from = request.GET.get("date_from")
    date_to = request.GET.get("date_to")
    due_date = request.GET.get("due_date")
    status = request.GET.get("status")
    if student:
        invoices = invoices.filter(ID_student__last_name__contains=student)
    if residence:
        invoices = invoices.filter(
            ID_due__ID_version__ID_agreement__ID_room__residence__name__contains=residence)
    if date_from:
        invoices = invoices.filter(ID_due__period_end__gte=date_from)
    if date_to:
        invoices = invoices.filter(ID_due__period_start__lte=date_to)
    if due_date:
        invoices = invoices.filter(due_date=due_date)
    if status:
        invoices = [i for i in invoices if i.status() == status]
    statuses = ["upcoming", "partially paid", "paid", "overdue", "cancelled"]
    return render(request, "invoice_list.html", {"invoices": invoices, "statuses": statuses})


@role_required(*FINANCE_ROLES)
def invoice_detail(request, pk):
    invoice = Invoice.objects.get(ID_invoice=pk)
    reason = request.POST.get("reason")
    if request.method == "POST" and reason and invoice.balance() == invoice.amount:
        invoice.is_cancelled = True
        invoice.cancel_reason = reason
        invoice.save()
        log_action(request, "update", invoice)
        return redirect("invoice_detail", pk=pk)
    return render(request, "invoice_detail.html", {"invoice": invoice})


# ---------- Payments and receipts ----------

def make_receipt(payment):
    Receipt.objects.create(number="REC-" + str(Receipt.objects.count() + 1).zfill(5),
                           ID_payment=payment)


@role_required(*FINANCE_ROLES)
def payment_add(request):
    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.ID_user = request.user
            payment.save()
            make_receipt(payment)
            log_action(request, "create", payment)
            tell_student(payment.ID_student, "Payment of £" + str(payment.amount) + " received")
            return redirect("payment_detail", pk=payment.ID_payment)
    else:
        form = PaymentForm()
    return render(request, "payment_form.html", {"form": form})


@role_required(*FINANCE_ROLES)
def payment_detail(request, pk):
    payment = Payment.objects.get(ID_payment=pk)
    allocations = PaymentAllocation.objects.filter(ID_payment=payment)
    left = payment.amount - sum(a.amount for a in allocations)
    is_reversed = Payment.objects.filter(ID_reversed=payment).exists()
    can_allocate = not payment.ID_reversed and not is_reversed and left > 0

    invoices = Invoice.objects.filter(ID_student=payment.ID_student, is_cancelled=False)
    open_ids = [i.pk for i in invoices if i.balance() > 0]
    form = AllocationForm(request.POST or None)
    form.fields["ID_invoice"].queryset = invoices.filter(pk__in=open_ids)
    message = ""

    if request.method == "POST" and can_allocate and form.is_valid():
        invoice = form.cleaned_data["ID_invoice"]
        amount = form.cleaned_data["amount"]
        if amount <= 0 or amount > left or amount > invoice.balance():
            message = "Amount is more than what is left or what is owed."
        else:
            allocation = form.save(commit=False)
            allocation.ID_payment = payment
            allocation.save()
            log_action(request, "create", allocation)
            return redirect("payment_detail", pk=pk)

    return render(request, "receipt_detail.html", {
        "payment": payment, "allocations": allocations, "left": left, "form": form,
        "message": message, "can_allocate": can_allocate, "is_reversed": is_reversed,
        "open_invoices": invoices.filter(pk__in=open_ids)})


@role_required(*FINANCE_ROLES)
def payment_correct(request, pk):
    original = Payment.objects.get(ID_payment=pk)
    reason = request.POST.get("reason")
    done = original.ID_reversed or Payment.objects.filter(ID_reversed=original).exists()
    if request.method != "POST" or not reason or done:
        return redirect("payment_detail", pk=pk)
    reversal = Payment.objects.create(
        ID_student=original.ID_student, amount=-original.amount, method=original.method,
        reference=original.reference, ID_reversed=original, reason=reason, ID_user=request.user)
    for a in PaymentAllocation.objects.filter(ID_payment=original):
        PaymentAllocation.objects.create(ID_payment=reversal, ID_invoice=a.ID_invoice, amount=-a.amount)
    make_receipt(reversal)
    log_action(request, "create", reversal)
    return redirect("payment_detail", pk=reversal.ID_payment)


@role_required(*FINANCE_ROLES)
def payment_list(request):
    payments = Payment.objects.all().order_by("-payment_date")
    student = request.GET.get("student")
    residence = request.GET.get("residence")
    date_from = request.GET.get("date_from")
    date_to = request.GET.get("date_to")
    staff = request.GET.get("staff")
    if student:
        payments = payments.filter(ID_student__last_name__contains=student)
    if residence:
        payments = payments.filter(
            paymentallocation__ID_invoice__ID_due__ID_version__ID_agreement__ID_room__residence__name__contains=residence
        ).distinct()
    if date_from:
        payments = payments.filter(payment_date__gte=date_from)
    if date_to:
        payments = payments.filter(payment_date__lte=date_to)
    if staff:
        payments = payments.filter(ID_user__username__contains=staff)
    return render(request, "payment_list.html", {"payments": payments})

# ---------- Security deposit ----------

def real_kind(t):
    # a reversal counts in the same column as the line it cancels
    return t.ID_reversed.kind if t.ID_reversed else t.kind


@role_required(*FINANCE_ROLES)
def deposit_detail(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    deposit, created = SecurityDeposit.objects.get_or_create(ID_agreement=agreement)
    version = agreement.versions.order_by("version_number").last()
    invoices = Invoice.objects.filter(ID_due__ID_version__ID_agreement=agreement, is_cancelled=False)
    open_ids = [i.pk for i in invoices if i.balance() > 0]
    ended = agreement.status in ["completed", "cancelled"]

    form = DepositForm(request.POST or None)
    form.fields["kind"].choices = DepositTransaction.KIND_CHOICES[:-1]  # no manual "reversal"
    form.fields["ID_invoice"].queryset = invoices.filter(pk__in=open_ids)
    message = ""

    if request.method == "POST" and form.is_valid():
        t = form.save(commit=False)
        if t.amount <= 0:
            message = "The amount must be positive."
        elif t.kind != "received" and not ended:
            message = "The agreement must be completed or cancelled first."
        elif t.kind != "received" and t.amount > deposit.remaining():
            message = "This is more than the deposit remaining."
        elif t.kind == "damage_deduction" and not t.reason:
            message = "Describe the damage in Reason."
        elif t.kind == "unpaid_deduction" and not t.ID_invoice:
            message = "Choose the unpaid invoice."
        elif t.kind == "unpaid_deduction" and t.amount > t.ID_invoice.balance():
            message = "This is more than the invoice balance."
        else:
            if t.kind != "unpaid_deduction":
                t.ID_invoice = None
            t.ID_deposit = deposit
            t.save()
            log_action(request, "create", t)
            return redirect("deposit_detail", pk=pk)

    totals = {"received": 0, "damage_deduction": 0, "unpaid_deduction": 0, "refund": 0}
    transactions = deposit.transactions.all()
    for t in transactions:
        totals[real_kind(t)] += t.amount
        t.can_reverse = not t.ID_reversed and not DepositTransaction.objects.filter(ID_reversed=t).exists()

    return render(request, "deposit_detail.html", {
        "agreement": agreement, "version": version, "form": form, "message": message,
        "totals": totals, "remaining": deposit.remaining(), "transactions": transactions,
        "outstanding": sum(i.balance() for i in invoices)})


@role_required(*FINANCE_ROLES)
def deposit_reverse(request, pk):
    old = DepositTransaction.objects.get(ID_transaction=pk)
    deposit = old.ID_deposit
    reason = request.POST.get("reason")
    done = old.ID_reversed or DepositTransaction.objects.filter(ID_reversed=old).exists()
    used = old.kind == "received" and old.amount > deposit.remaining()
    if request.method == "POST" and reason and not done and not used:
        reversal = DepositTransaction.objects.create(
            ID_deposit=deposit, kind="reversal", amount=-old.amount, reason=reason,
            ID_invoice=old.ID_invoice, ID_reversed=old)
        log_action(request, "create", reversal)
    return redirect("deposit_detail", pk=deposit.ID_agreement.ID_agreement)