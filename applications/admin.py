from django.contrib import admin
from .models import University, Student, Booking

admin.site.register([University, Student, Booking])
