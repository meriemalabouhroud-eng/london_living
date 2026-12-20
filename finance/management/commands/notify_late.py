from django.core.management.base import BaseCommand

from dashboard.models import Notification
from dashboard.notifications import notify
from finance.models import Invoice


class Command(BaseCommand):
    help = "Warns the students who have an overdue invoice"

    def handle(self, *args, **options):
        count = 0
        for invoice in Invoice.objects.filter(is_cancelled=False):
            user = invoice.ID_student.user
            if user is None or invoice.status() != "overdue":
                continue
            message = invoice.number + " is overdue: £" + str(invoice.balance())
            # the same warning is not sent twice
            if not Notification.objects.filter(user=user, message=message).exists():
                notify(user, message)
                count += 1
        self.stdout.write(str(count) + " notification(s) sent.")
        