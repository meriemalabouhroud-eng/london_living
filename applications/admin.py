from django.contrib import admin
from .models import University, Student, Booking, GuarantorPolicy

admin.site.register([University, Student, Booking, GuarantorPolicy])
