from django.contrib import admin
from .models import (Agreement, AgreementVersion, RightToRentCheck, PaymentDue, Invoice,
                     Payment, PaymentAllocation, Receipt, SecurityDeposit, DepositTransaction)

admin.site.register(Agreement)
admin.site.register(AgreementVersion)
admin.site.register(RightToRentCheck)
admin.site.register(PaymentDue)
admin.site.register(Invoice)
admin.site.register(Payment)
admin.site.register(PaymentAllocation)
admin.site.register(Receipt)
admin.site.register(SecurityDeposit)
admin.site.register(DepositTransaction)