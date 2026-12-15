from django.db import models
from django.conf import settings
class Favourite(models.Model):
    SHORTCUTS = [
        ("request_create", "New maintenance request"),
        ("request_list", "Maintenance requests"),
        ("complaint_create", "New complaint"),
        ("complaint_list", "Complaints"),
        ("room_list", "Rooms"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    url_name = models.CharField(max_length=50, choices=SHORTCUTS)
class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "url_name"], name="unique_favourite"),
        ]
class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.CharField(max_length=200)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)        