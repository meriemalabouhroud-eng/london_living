from django.shortcuts import get_object_or_404, redirect,render
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Favourite, Notification
from maintenance.models import MaintenanceRequest
from properties.models import Room
from accounts.decorators import role_required
from dashboard.roles import has_role
from django.db.models import Count, Q
from .forms import ApplicationFilterForm, RoomFilterForm
from datetime import timedelta
from django.utils import timezone
from applications.models import Application, ApplicationChoice, Booking
from .stats import monthly_occupancy
from finance.models import Invoice, Payment, PaymentDue
from django.db.models import Sum
@login_required
def home(request):
    return render(request, "dashboard/home.html", {
        "favourites": Favourite.objects.filter(user=request.user),
        "shortcuts": Favourite.SHORTCUTS,
        "cards": get_cards(request.user),
        "can_occupancy": has_role(request.user, "Residence Manager"),
        "can_applications": has_role(request.user, "Residence Manager", "Accommodation Officer"),
        **get_student_data(request.user),
        "balances": get_balances() if has_role(request.user, "Finance Officer") else None,
    })

def unpaid_invoices(student=None):
    invoices = Invoice.objects.filter(is_cancelled=False).select_related("ID_student").order_by("due_date")
    if student is not None:
        invoices = invoices.filter(ID_student=student)
    return [i for i in invoices if i.balance() > 0]


def get_balances():
    totals = {}
    for invoice in unpaid_invoices():
        totals[invoice.ID_student] = totals.get(invoice.ID_student, 0) + invoice.balance()
    return sorted(totals.items(), key=lambda pair: pair[1], reverse=True)[:10]
def get_student_data(user):
    student = getattr(user, "student", None)
    if student is None:
        return {}
    return {
        "student": student,
        "applications": student.applications.order_by("-created_at"),
        "bookings": Booking.objects.filter(student=student).select_related("room").order_by("-start_date"),
        "dues": [(i, i.balance(), i.status()) for i in unpaid_invoices(student)],
        "latest_notifications": Notification.objects.filter(user=user).order_by("-created_at")[:5],
    }

def get_cards(user):
    cards = []
    open_requests = MaintenanceRequest.objects.exclude(status__in=["resolved", "closed", "rejected"])
    if has_role(user, "Residence Manager"):
        cards += [
            ("Available rooms", Room.objects.filter(status="available").count()),
            ("Occupied rooms", Room.objects.filter(status="occupied").count()),
            ("Unavailable rooms", Room.objects.filter(status__in=["under_maintenance", "unavailable"]).count()),
            ("Open incidents", open_requests.count()),
            ("Overdue interventions", sum(r.is_overdue for r in open_requests)),
        ]
    if has_role(user, "Residence Manager"):
        today = timezone.localdate()
        next_week = today + timedelta(days=7)
        confirmed = Booking.objects.filter(status="confirmed")
        cards += [
            ("Arrivals (7 days)", confirmed.filter(start_date__range=(today, next_week)).count()),
            ("Departures (7 days)", confirmed.filter(end_date__range=(today, next_week)).count()),
        ]
    if has_role(user, "Accommodation Officer"):
        applications = Application.objects.select_related("student")
        to_decide = applications.filter(status__in=["new", "review"])
        incomplete = applications.filter(status__in=["new", "review", "incomplete"])
        cards += [
            ("New applications", applications.filter(status="new").count()),
            ("Incomplete files", sum(bool(a.missing_items()) for a in incomplete)),
            ("Awaiting decision", to_decide.count()),
            ("Bookings to confirm", Booking.objects.filter(status="pending").count()),
        ]   
    if has_role(user, "Finance Officer"):
        today = timezone.localdate()
        unpaid = unpaid_invoices()
        received = Payment.objects.filter(payment_date__year=today.year, payment_date__month=today.month)
        cards += [
            ("Dues next 30 days", PaymentDue.objects.filter(
                is_cancelled=False, due_date__range=(today, today + timedelta(days=30))).count()),
            ("Payments this month", received.aggregate(t=Sum("amount"))["t"] or 0),
            ("Unpaid invoices", len(unpaid)),
            ("Overdue invoices", sum(i.status() == "overdue" for i in unpaid)),
        ]     
    if user.groups.filter(name="Student").exists():
        cards += [
            ("My open requests", open_requests.filter(student=user).count()),
            ("Unread messages", Notification.objects.filter(user=user, is_read=False).count()),
        ]
    return cards
@login_required
@require_POST
def add_favourite(request):
    url_name = request.POST.get("url_name")
    if url_name in dict(Favourite.SHORTCUTS):
        Favourite.objects.get_or_create(user=request.user, url_name=url_name)
    return redirect("dashboard")


@login_required
@require_POST
def remove_favourite(request, pk):
    Favourite.objects.filter(pk=pk, user=request.user).delete()
    return redirect("dashboard")
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "dashboard/notifications.html", {"notifications": notifications})


@login_required
@require_POST
def mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect("notification_list")
def rate(occupied, total):
    return round(occupied * 100 / total, 1) if total else 0


def occupancy_by(rooms, field):
    operable = ~Q(status__in=["under_maintenance", "unavailable"])
    rows = rooms.values(field).annotate(
        total=Count("id", filter=operable),
        occupied=Count("id", filter=Q(status="occupied")),
    ).order_by(field)
    return {
        "labels": [row[field] for row in rows],
        "values": [rate(row["occupied"], row["total"]) for row in rows],
    }


@login_required
@role_required("Residence Manager")
def analytics(request):
    rooms = Room.objects.all()
    filters = RoomFilterForm(request.GET or None)
    if filters.is_valid():
        lookups = {
            "residence": "residence",
            "borough": "residence__borough",
            "room_type": "room_type",
            "status": "status",
        }
        for field, lookup in lookups.items():
            value = filters.cleaned_data[field]
            if value:
                rooms = rooms.filter(**{lookup: value})

    operable = rooms.exclude(status__in=["under_maintenance", "unavailable"]).count()
    occupied = rooms.filter(status="occupied").count()
    by_status = rooms.values("status").annotate(total=Count("id")).order_by("status")
    year = timezone.localdate().year
    if filters.is_valid() and filters.cleaned_data["year"]:
        year = filters.cleaned_data["year"]
    operable_rooms = rooms.exclude(status__in=["under_maintenance", "unavailable"])
    periods = Booking.objects.filter(
        status="confirmed", room__in=operable_rooms,
    ).values_list("room_id", "start_date", "end_date")
    monthly = monthly_occupancy(list(periods), operable, year)
    return render(request, "dashboard/analytics.html", {
        "filters": filters,
        "year": year,
        "operable": operable,
        "occupied": occupied,
        "available": rooms.filter(status="available").count(),
        "reserved": rooms.filter(status="reserved").count(),
        "occupancy_rate": rate(occupied, operable),
        "chart_data": {
            "status": {
                "labels": [row["status"] for row in by_status],
                "values": [row["total"] for row in by_status],
            },
            "residence": occupancy_by(rooms, "residence__name"),
            "type": occupancy_by(rooms, "room_type"),
            "monthly": {
               "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                "values": monthly,
            },
        },
    })
def count_by(choices, field):
    rows = choices.values(field).annotate(total=Count("application", distinct=True)).order_by(field)
    return {
        "labels": [row[field] or "Not specified" for row in rows],
        "values": [row["total"] for row in rows],
    }


@role_required("Residence Manager", "Accommodation Officer")
def application_analytics(request):
    applications = Application.objects.all()
    filters = ApplicationFilterForm(request.GET or None)
    if filters.is_valid():
        data = filters.cleaned_data
        if data["status"]:
            applications = applications.filter(status=data["status"])
        if data["date_from"]:
            applications = applications.filter(created_at__date__gte=data["date_from"])
        if data["date_to"]:
            applications = applications.filter(created_at__date__lte=data["date_to"])
        wanted = {}
        for field in ["borough", "residence", "room_type"]:
            if data[field]:
                wanted["choices__" + field] = data[field]
        if wanted:
            applications = applications.filter(choices__rank=1, **wanted)

    complete = [a for a in applications.select_related("student") if not a.missing_items()]
    confirmed_students = set(
        Booking.objects.filter(status="confirmed").values_list("student_id", flat=True))
    converted = sum(a.student_id in confirmed_students for a in complete)

    labels = dict(Application.STATUS_CHOICES)
    by_status = applications.values("status").annotate(total=Count("id")).order_by("status")
    first_choices = ApplicationChoice.objects.filter(rank=1, application__in=applications)

    return render(request, "dashboard/application_analytics.html", {
        "filters": filters,
        "received": applications.count(),
        "accepted": applications.filter(status="accepted").count(),
        "refused": applications.filter(status="refused").count(),
        "waiting": applications.filter(status="waiting").count(),
        "complete": len(complete),
        "converted": converted,
        "conversion_rate": rate(converted, len(complete)),
        "chart_data": {
            "status": {
                "labels": [labels[row["status"]] for row in by_status],
                "values": [row["total"] for row in by_status],
            },
            "borough": count_by(first_choices, "borough"),
            "residence": count_by(first_choices, "residence__name"),
            "type": count_by(first_choices, "room_type"),
        },
    })