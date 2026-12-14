from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import ConfirmForm, RequestFilterForm, ComplaintAnswerForm, ComplaintForm, MaintenanceRequestForm, WorkOrderForm
from .models import Complaint, MaintenanceRequest
from accounts.decorators import role_required
from accounts.utils import log_action
from .services import block_room, release_room
from dashboard.roles import has_role
from dashboard.notifications import notify
from django.db.models import Q
@login_required
def request_create(request):
    form = MaintenanceRequestForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        item = form.save(commit=False)
        item.student = request.user
        item.save()
        messages.success(request, f"Request {item.number} sent")
        return redirect("request_list")
    return render(request, "maintenance/form.html", {"form": form})
@login_required
def request_list(request):
    items = MaintenanceRequest.objects.select_related("room", "facility").order_by("-created_at")
    if request.user.groups.filter(name="Student").exists():
        items = items.filter(student=request.user)

    filters = RequestFilterForm(request.GET or None)
    if filters.is_valid():
        lookups = {
            "status": "status",
            "urgency": "urgency",
            "category": "category",
            "technician": "work_orders__technician",
            "room": "room",
            "date_from": "created_at__date__gte",
            "date_to": "created_at__date__lte",
        }
        for field, lookup in lookups.items():
            value = filters.cleaned_data[field]
            if value:
                items = items.filter(**{lookup: value})
        residence = filters.cleaned_data["residence"]
        if residence:
            items = items.filter(Q(room__residence=residence) | Q(facility__residence=residence))
    return render(request, "maintenance/list.html", {
        "items": items.distinct(),
        "filters": filters,
        "statuses": MaintenanceRequest.Status.choices,
        "can_manage": has_role(request.user, "Residence Manager", "Maintenance"),
    })


@login_required
def confirm_request(request, pk):
    item = get_object_or_404(MaintenanceRequest, pk=pk, student=request.user, status="resolved")
    form = ConfirmForm(request.POST or None)
    if form.is_valid():
        item.rating = form.cleaned_data["rating"]
        item.feedback = form.cleaned_data["feedback"]
        item.status = "closed"
        item.save()
        log_action(request, "repair confirmed", item)
        return redirect("request_list")
    return render(request, "maintenance/confirm.html", {"item": item, "form": form})
@login_required
@role_required("Residence Manager", "Maintenance")
@require_POST
def change_status(request, pk):
    item = get_object_or_404(MaintenanceRequest, pk=pk)
    new_status = request.POST.get("status")
    if new_status in MaintenanceRequest.Status.values:
        item.status = new_status
        if new_status == "resolved":
            item.resolved_at = timezone.now()
        item.save()
        log_action(request, f"status: {new_status}", item)
        if new_status in ("resolved", "closed", "rejected"):
            release_room(item, request.user)
        notify(item.student, f"{item.number}: {item.get_status_display()}")
        messages.success(request, f"{item.number} updated")
    return redirect("request_list")
@login_required
@role_required("Residence Manager", "Maintenance")
def work_order_create(request, pk):
    item = get_object_or_404(MaintenanceRequest, pk=pk)
    form = WorkOrderForm(request.POST or None)
    if form.is_valid():
        order = form.save(commit=False)
        order.request = item
        order.save()
        log_action(request, "work order added", item)
        notify(item.student, f"{item.number}: intervention scheduled")
        if item.status in ("new", "triage"):
            item.status = "planned"
            item.save()
            if form.cleaned_data["block_room"]:
             block_room(item, request.user)
        return redirect("work_order_create", pk=item.pk)
    return render(request, "maintenance/work_order.html", {
        "item": item, "form": form, "orders": item.work_orders.order_by("scheduled_for")})
@login_required
def complaint_list(request):
    can_manage = has_role(request.user, "Residence Manager")
    complaints = Complaint.objects.order_by("-created_at")
    if not can_manage:
        complaints = complaints.filter(student=request.user)
    return render(request, "maintenance/complaint_list.html",
                  {"complaints": complaints, "can_manage": can_manage})


@login_required
def complaint_create(request):
    form = ComplaintForm(request.POST or None)
    if form.is_valid():
        complaint = form.save(commit=False)
        complaint.student = request.user
        complaint.save()
        return redirect("complaint_list")
    return render(request, "maintenance/complaint_form.html", {"form": form, "title": "New complaint"})


@login_required
@role_required("Residence Manager")
def complaint_answer(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    form = ComplaintAnswerForm(request.POST or None, instance=complaint)
    if form.is_valid():
        form.save()
        log_action(request, "complaint answered", complaint)
        notify(complaint.student, f"Answer to your complaint: {complaint.subject}")
        return redirect("complaint_list")
    return render(request, "maintenance/complaint_form.html",
                  {"form": form, "title": complaint.subject, "complaint": complaint})