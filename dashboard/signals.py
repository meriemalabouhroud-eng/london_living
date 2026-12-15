from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from applications.models import Application, Booking
from .notifications import notify


@receiver(pre_save, sender=Application)
@receiver(pre_save, sender=Booking)
def remember_old_status(sender, instance, **kwargs):
    old = sender.objects.filter(pk=instance.pk).first()
    instance.old_status = old.status if old else None


@receiver(post_save, sender=Application)
def application_changed(sender, instance, created, **kwargs):
    user = instance.student.user
    if user is None or instance.old_status == instance.status:
        return
    if created:
        notify(user, "Your application has been received")
    else:
        notify(user, f"Your application is now: {instance.get_status_display()}")


@receiver(post_save, sender=Booking)
def booking_changed(sender, instance, created, **kwargs):
    user = instance.student.user
    if user is None or instance.old_status == instance.status:
        return
    if created and instance.status == "pending":
        notify(user, f"You received an offer for room {instance.room}")
    else:
        notify(user, f"Your booking for room {instance.room} is now: {instance.get_status_display()}")