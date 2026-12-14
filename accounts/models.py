from django.conf import settings
from django.db import models


class ActionLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                             null=True, blank=True)
    action = models.CharField(max_length=20)        # create, update, delete
    model_name = models.CharField(max_length=50)    # Room, Residence, ...
    object_repr = models.CharField(max_length=200)  # text describing the record
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.user} {self.action} {self.model_name} {self.object_repr}"