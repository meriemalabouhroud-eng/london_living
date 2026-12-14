from django.contrib import admin
from .models import MaintenanceRequest

@admin.register(MaintenanceRequest)
class MaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = ["number", "location", "category", "urgency", "status", "is_overdue"]
    list_filter = ["status", "urgency", "category"]

