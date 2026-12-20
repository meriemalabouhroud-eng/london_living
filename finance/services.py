from .models import Agreement, Invoice, SecurityDeposit


def closing_problems(booking):
    # Money problems that stop the occupancy file from being closed (Section 4).
    # An empty list means that payments and deposit are settled.
    problems = []
    agreement = Agreement.objects.filter(ID_booking=booking).first()
    if agreement is None:
        return problems

    invoices = Invoice.objects.filter(ID_due__ID_version__ID_agreement=agreement, is_cancelled=False)
    unpaid = sum(i.balance() for i in invoices)
    if unpaid > 0:
        problems.append("Unpaid invoices: £" + str(unpaid))

    deposit = SecurityDeposit.objects.filter(ID_agreement=agreement).first()
    if deposit and deposit.remaining() > 0:
        problems.append("Security deposit not settled: £" + str(deposit.remaining()) + " still held")
    return problems
