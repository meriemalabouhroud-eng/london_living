from django.contrib.auth.models import User
from django.db import models
from django.db.models import Sum
from django.utils import timezone


class Agreement(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("sent", "Sent"),
        ("accepted", "Accepted"),
        ("active", "Active"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    ID_agreement = models.AutoField(primary_key=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    ID_booking = models.OneToOneField("applications.Booking", on_delete=models.PROTECT)
    ID_room = models.ForeignKey("properties.Room", on_delete=models.PROTECT)
    # extra adults living in the unit
    occupants = models.ManyToManyField("applications.Student", related_name="agreements", blank=True)

    def __str__(self):
        return "Agreement " + str(self.ID_agreement) + " - " + str(self.ID_booking)


class AgreementVersion(models.Model):
    FREQUENCY_CHOICES = [("weekly", "Weekly"), ("monthly", "Monthly")]

    ID_version = models.AutoField(primary_key=True)
    ID_agreement = models.ForeignKey(Agreement, on_delete=models.PROTECT, related_name="versions")
    version_number = models.IntegerField(default=1)
    start_date = models.DateField()
    end_date = models.DateField()
    rent_amount = models.DecimalField(max_digits=8, decimal_places=2)
    billing_frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES)
    deposit_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    included_services = models.TextField(blank=True)
    residence_rules = models.TextField(blank=True)
    amendment_note = models.TextField(blank=True)
    date_sent = models.DateField(null=True, blank=True)

    def __str__(self):
        return "Version " + str(self.version_number) + " of agreement " + str(self.ID_agreement_id)


class RightToRentCheck(models.Model):
    ID_check = models.AutoField(primary_key=True)
    ID_agreement = models.ForeignKey(Agreement, on_delete=models.PROTECT, related_name="checks")
    ID_student = models.ForeignKey("applications.Student", on_delete=models.PROTECT)
    check_date = models.DateField(default=timezone.now)
    method = models.CharField(max_length=50)
    result = models.CharField(max_length=50)
    evidence = models.FileField(upload_to="evidence/", blank=True)

    def __str__(self):
        return "Check " + str(self.ID_check) + " - " + str(self.ID_student)


class PaymentDue(models.Model):
    ID_due = models.AutoField(primary_key=True)
    ID_version = models.ForeignKey(AgreementVersion, on_delete=models.PROTECT, related_name="dues")
    period_start = models.DateField()
    period_end = models.DateField()
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    is_cancelled = models.BooleanField(default=False)

    def __str__(self):
        return "Due " + str(self.ID_due) + " on " + str(self.due_date)


class Invoice(models.Model):
    ID_invoice = models.AutoField(primary_key=True)
    number = models.CharField(max_length=20, unique=True)
    ID_due = models.ForeignKey(PaymentDue, on_delete=models.PROTECT)
    ID_student = models.ForeignKey("applications.Student", on_delete=models.PROTECT)
    issue_date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    included_items = models.TextField(blank=True)
    separate_items = models.TextField(blank=True)
    is_cancelled = models.BooleanField(default=False)
    cancel_reason = models.CharField(max_length=200, blank=True)

    def balance(self):
        paid = self.allocations.aggregate(total=Sum("amount"))["total"] or 0
        from_deposit = self.deductions.aggregate(total=Sum("amount"))["total"] or 0
        return self.amount - paid - from_deposit

    def status(self):
        if self.is_cancelled:
            return "cancelled"
        if self.balance() <= 0:
            return "paid"
        if self.due_date < timezone.localdate():
            return "overdue"
        if self.balance() < self.amount:
            return "partially paid"
        return "upcoming"

    def __str__(self):
        return self.number


class Payment(models.Model):
    ID_payment = models.AutoField(primary_key=True)
    ID_student = models.ForeignKey("applications.Student", on_delete=models.PROTECT)
    payment_date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    method = models.CharField(max_length=30)
    reference = models.CharField(max_length=50, blank=True)
    # a correction is a new negative payment that points to the wrong one
    ID_reversed = models.OneToOneField("self", on_delete=models.PROTECT, null=True, blank=True)
    reason = models.CharField(max_length=200, blank=True)
    ID_user = models.ForeignKey(User, on_delete=models.PROTECT)

    def __str__(self):
        return "Payment " + str(self.ID_payment) + " - " + str(self.amount)


class PaymentAllocation(models.Model):
    ID_allocation = models.AutoField(primary_key=True)
    ID_payment = models.ForeignKey(Payment, on_delete=models.PROTECT)
    ID_invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="allocations")
    amount = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return str(self.amount) + " on " + str(self.ID_invoice)


class Receipt(models.Model):
    ID_receipt = models.AutoField(primary_key=True)
    number = models.CharField(max_length=20, unique=True)
    issue_date = models.DateField(default=timezone.now)
    ID_payment = models.OneToOneField(Payment, on_delete=models.PROTECT)

    def __str__(self):
        return self.number


class SecurityDeposit(models.Model):
    ID_deposit = models.AutoField(primary_key=True)
    ID_agreement = models.OneToOneField(Agreement, on_delete=models.PROTECT)

    def remaining(self):
        total = 0
        for t in self.transactions.all():
            # a reversal (negative amount) cancels the type it points to
            kind = t.ID_reversed.kind if t.ID_reversed else t.kind
            if kind == "received":
                total += t.amount
            else:
                total -= t.amount
        return total

    def __str__(self):
        return "Deposit of " + str(self.ID_agreement)


class DepositTransaction(models.Model):
    KIND_CHOICES = [
        ("received", "Received"),
        ("damage_deduction", "Damage deduction"),
        ("unpaid_deduction", "Unpaid amount deduction"),
        ("refund", "Refund"),
        ("reversal", "Reversal"),
    ]
    ID_transaction = models.AutoField(primary_key=True)
    ID_deposit = models.ForeignKey(SecurityDeposit, on_delete=models.PROTECT, related_name="transactions")
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    date = models.DateField(default=timezone.now)
    reason = models.CharField(max_length=200, blank=True)
    ID_invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, null=True, blank=True, related_name="deductions")
    ID_reversed = models.OneToOneField("self", on_delete=models.PROTECT, null=True, blank=True)

    def __str__(self):
        return self.kind + " " + str(self.amount)