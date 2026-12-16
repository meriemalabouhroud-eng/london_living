from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from maintenance.models import Complaint, MaintenanceRequest, WorkOrder
from properties.models import Room


def make_user(username, group):
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password("demo1234")
        user.save()
    user.groups.add(Group.objects.get_or_create(name=group)[0])
    return user


class Command(BaseCommand):
    help = "Load demo maintenance requests, work orders and complaints"

    def handle(self, *args, **options):
        if MaintenanceRequest.objects.filter(description__startswith="[demo]").exists():
            self.stdout.write("Maintenance demo data already loaded")
            return
        rooms = list(Room.objects.all()[:6])
        if not rooms:
            self.stdout.write("No rooms found: run load_demo_data first")
            return

        student = make_user("demo_student", "Student")
        tech = make_user("demo_tech", "Maintenance")
        now = timezone.now()

        # category, urgency, status, days ago, description
        rows = [
            ("plumbing", "high", "new", 3, "Water leaking under the sink"),
            ("electricity", "medium", "triage", 1, "Socket not working"),
            ("heating", "low", "planned", 2, "Radiator is cold"),
            ("internet", "medium", "in_progress", 5, "No wifi in the room"),
            ("plumbing", "high", "waiting", 4, "Broken tap, part ordered"),
            ("furniture", "low", "resolved", 6, "Wardrobe door loose"),
            ("other", "low", "closed", 10, "Window handle broken"),
            ("electricity", "high", "rejected", 8, "Request about a private lamp"),
        ]
        for i, (cat, urg, status, days, text) in enumerate(rows):
            item = MaintenanceRequest.objects.create(
                student=student, room=rooms[i % len(rooms)], category=cat,
                urgency=urg, status=status, description=f"[demo] {text}")
            created_at = now - timedelta(days=days)
            fields = {"created_at": created_at}
            if status in ("resolved", "closed"):
                fields["resolved_at"] = created_at + timedelta(days=1)
            if status == "closed":
                fields["rating"] = 4
                fields["feedback"] = "Fast and polite"
            MaintenanceRequest.objects.filter(pk=item.pk).update(**fields)
            if status in ("planned", "in_progress", "waiting", "resolved", "closed"):
                WorkOrder.objects.create(
                    request=item, technician=tech,
                    scheduled_for=created_at + timedelta(days=1),
                    diagnosis=text, actions="Checked and repaired",
                    duration_minutes=45)

        Complaint.objects.create(student=student, subject="Noise at night",
                                 message="Loud music after midnight in block B")
        Complaint.objects.create(student=student, subject="Dirty kitchen",
                                 message="The shared kitchen is not cleaned",
                                 answer="Cleaning schedule has been updated.",
                                 is_closed=True)
        self.stdout.write("Maintenance demo data loaded (users demo_student / demo_tech, password demo1234)")