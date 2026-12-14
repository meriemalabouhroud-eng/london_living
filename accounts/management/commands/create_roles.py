from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

ROLES = [
    "Student",
    "Accommodation Officer",
    "Residence Manager",
    "Finance Officer",
    "Reception",
    "Maintenance",
]


class Command(BaseCommand):
    help = "Create the user roles as Django groups"

    def handle(self, *args, **options):
        for name in ROLES:
            group, created = Group.objects.get_or_create(name=name)
            self.stdout.write(("Created: " if created else "Already exists: ") + name)