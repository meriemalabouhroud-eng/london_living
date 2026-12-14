from django.contrib import admin
from .models import Residence, Building, AccommodationType, Pricing, Room, RoomStatusHistory
admin.site.register(RoomStatusHistory)

admin.site.register(Residence)
admin.site.register(Building)
admin.site.register(AccommodationType)
admin.site.register(Pricing)
admin.site.register(Room)