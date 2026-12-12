from django.shortcuts import render, redirect
from django.utils import timezone
from .forms import AgreementForm
from .models import Agreement

NEXT_STATUS = {"draft": "sent", "sent": "accepted", "accepted": "active", "active": "completed"}


def agreement_list(request):
    agreements = Agreement.objects.all()
    query = request.GET.get("search")
    if query:
        agreements = agreements.filter(ID_booking__student__last_name__contains=query)
    return render(request, "agreement_list.html", {"agreements": agreements})


def agreement_add(request):
    if request.method == "POST":
        form = AgreementForm(request.POST)
        if form.is_valid():
            agreement = form.save(commit=False)
            agreement.ID_room = agreement.ID_booking.room  # room comes from the booking
            agreement.save()
            form.save_m2m()  # saves the occupants
            return redirect("agreement_detail", pk=agreement.ID_agreement)
    else:
        form = AgreementForm()
    return render(request, "agreement_form.html", {"form": form})


def agreement_detail(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    return render(request, "agreement_detail.html", {"agreement": agreement})


def agreement_next(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    version = agreement.versions.order_by("version_number").last()
    # an agreement with no version cannot move forward
    if request.method == "POST" and version and agreement.status in NEXT_STATUS:
        agreement.status = NEXT_STATUS[agreement.status]
        agreement.save()
        if agreement.status == "sent":
            version.date_sent = timezone.localdate()
            version.save()
    return redirect("agreement_detail", pk=pk)


def agreement_cancel(request, pk):
    agreement = Agreement.objects.get(ID_agreement=pk)
    if request.method == "POST" and agreement.status != "completed":
        agreement.status = "cancelled"
        agreement.save()
        return redirect("agreement_list")
    return render(request, "agreement_cancel.html", {"agreement": agreement})