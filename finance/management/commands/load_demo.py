from datetime import date, timedelta

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from applications.models import Application, Booking, Student
from finance.models import (Agreement, AgreementVersion, DepositTransaction, Invoice, Payment,
                            PaymentAllocation, RightToRentCheck, SecurityDeposit)
from finance.views import generate_schedule, make_receipt
from properties.models import Residence, Room


def pay(student, user, amount, allocations):
    # record one payment, its receipt and its allocations
    payment = Payment.objects.create(ID_student=student, amount=amount, method="bank transfer",
                                     reference="DEMO", ID_user=user)
    make_receipt(payment)
    for invoice, part in allocations:
        PaymentAllocation.objects.create(ID_payment=payment, ID_invoice=invoice, amount=part)
    return payment


class Command(BaseCommand):
    help = "Creates demo data for the finance app"

    def handle(self, *args, **options):
        if Student.objects.filter(email="demo.student@example.com").exists():
            self.stdout.write("Demo data already exists.")
            return

        today = timezone.localdate()
        start = today - timedelta(days=14)
        end = start + timedelta(days=55)  # 8 weeks

        # a finance officer to log in with (username finance_demo, password demo1234)
        group, created = Group.objects.get_or_create(name="Finance Officer")
        user, created = User.objects.get_or_create(username="finance_demo")
        user.set_password("demo1234")
        user.save()
        user.groups.add(group)

        # 1. residence, rooms with different statuses, student, application, booking
        residence, created = Residence.objects.get_or_create(
            code="DEMO", defaults={"name": "Demo House", "borough": "Camden", "postcode": "NW1"})
        rooms = [("DEMO-R1", "occupied"), ("DEMO-R2", "available"), ("DEMO-R3", "reserved"),
                 ("DEMO-R4", "being_prepared"), ("DEMO-R5", "under_maintenance"),
                 ("DEMO-R6", "unavailable")]
        for code, status in rooms:
            Room.objects.get_or_create(code=code, defaults={
                "residence": residence, "room_type": "studio", "weekly_rate": 100, "status": status})
        room = Room.objects.get(code="DEMO-R1")
        # a student account to log in with (username lina_demo, password demo1234)
        student_group, created = Group.objects.get_or_create(name="Student")
        student_user, created = User.objects.get_or_create(username="lina_demo")
        student_user.set_password("demo1234")
        student_user.save()
        student_user.groups.add(student_group)
        student = Student.objects.create(first_name="Lina", last_name="Demo", user=student_user,
                                         email="demo.student@example.com", date_of_birth=date(2004, 5, 10))
        application = Application.objects.create(student=student, arrival_date=start, end_date=end,
                                                 weekly_budget=120, status="accepted")
        booking = Booking.objects.create(student=student, room=room, application=application,
                                         start_date=start, end_date=end, status="confirmed")

        # 2. agreement, version and Right to Rent
        agreement = Agreement.objects.create(ID_booking=booking, ID_room=room, status="active")
        version = AgreementVersion.objects.create(
            ID_agreement=agreement, version_number=1, start_date=start, end_date=end, rent_amount=100,
            billing_frequency="weekly", deposit_amount=500, included_services="Internet, water, heating",
            residence_rules="No smoking", date_sent=start)
        RightToRentCheck.objects.create(ID_agreement=agreement, ID_student=student,
                                        method="online share code", result="passed")

        # 3. schedule -> invoices
        generate_schedule(agreement, version)
        invoices = []
        for due in version.dues.order_by("period_start")[:4]:
            invoices.append(Invoice.objects.create(
                number="INV-" + str(Invoice.objects.count() + 1).zfill(5), ID_due=due, ID_student=student,
                due_date=due.due_date, amount=due.amount, included_items=version.included_services))

        # 4. one payment on two invoices, then a mistake and its correction
        pay(student, user, 140, [(invoices[0], 100), (invoices[2], 40)])
        wrong = pay(student, user, 25, [(invoices[3], 25)])
        reversal = pay(student, user, -25, [(invoices[3], -25)])
        reversal.ID_reversed = wrong
        reversal.reason = "Recorded twice"
        reversal.save()

        # 5. deposit
        deposit = SecurityDeposit.objects.create(ID_agreement=agreement)
        DepositTransaction.objects.create(ID_deposit=deposit, kind="received", amount=500)

        for invoice in invoices:
            self.stdout.write(invoice.number + ": balance " + str(invoice.balance()) + ", " + invoice.status())
        self.stdout.write("Deposit remaining: " + str(deposit.remaining()))
        self.stdout.write("Logins: finance_demo / demo1234 and lina_demo / demo1234")