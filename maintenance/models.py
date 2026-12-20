from django.db import models
from django.conf import settings
from datetime import timedelta
from django.utils import timezone
from django.core.exceptions import ValidationError
class MaintenanceRequest(models.Model):
        class Category(models.TextChoices):
         PLUMBING = "plumbing", "Plumbing"
         ELECTRICITY = "electricity", "Electricity"
         HEATING = "heating", "Heating"
         FURNITURE = "furniture", "Furniture"
         INTERNET = "internet", "Internet"
         OTHER = "other", "Other"
        class Urgency(models.TextChoices):
         LOW = "low", "Low"
         MEDIUM = "medium", "Medium"
         HIGH = "high", "High" 
        class Status(models.TextChoices):
         NEW = "new", "New"
         TRIAGE = "triage", "To qualify"
         PLANNED = "planned", "Planned"
         IN_PROGRESS = "in_progress", "In progress"
         WAITING = "waiting", "Waiting for part / contractor"
         RESOLVED = "resolved", "Resolved"
         CLOSED = "closed", "Closed"
         REJECTED = "rejected", "Rejected" 
        student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT) 
        room = models.ForeignKey("properties.Room", on_delete=models.PROTECT, null=True, blank=True)
        facility = models.ForeignKey("properties.SharedFacility", on_delete=models.PROTECT, null=True, blank=True)
        category = models.CharField(max_length=20, choices=Category.choices)
        urgency = models.CharField(max_length=10, choices=Urgency.choices, default=Urgency.MEDIUM)
        status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
        description = models.TextField()
        photo = models.ImageField(upload_to="maintenance/", blank=True)
        created_at = models.DateTimeField(auto_now_add=True)
        resolved_at = models.DateTimeField(null=True, blank=True)
        rating = models.PositiveSmallIntegerField(null=True, blank=True)
        feedback = models.TextField(blank=True)
        room_status_before = models.CharField(max_length=20, blank=True, editable=False)
        TARGET_HOURS = {"low": 168, "medium": 72, "high": 24}

        def clean(self):
            if bool(self.room) == bool(self.facility):
                raise ValidationError("Choose a room or a common space (only one).")

        @property
        def location(self):
            return self.room or self.facility
        @property
        def number(self):
         return f"MR-{self.pk:05d}"

        @property
        def is_overdue(self):
         if self.status in ("resolved", "closed", "rejected"):
            return False
         limit = self.created_at + timedelta(hours=self.TARGET_HOURS[self.urgency])
         return timezone.now() > limit

        def __str__(self):
         return self.number
class WorkOrder(models.Model):
    request = models.ForeignKey(MaintenanceRequest, on_delete=models.CASCADE, related_name="work_orders")
    technician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True)
    contractor = models.CharField(max_length=100, blank=True)
    scheduled_for = models.DateTimeField()
    diagnosis = models.TextField(blank=True)
    actions = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(null=True, blank=True) 
class Complaint(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    subject = models.CharField(max_length=100)
    message = models.TextField()
    answer = models.TextField(blank=True)
    is_closed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)     
    def __str__(self):
        return self.subject