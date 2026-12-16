from datetime import datetime
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from applications.models import Booking
from .models import Room, UnavailablePeriod


@login_required
def availability_search(request):
    rooms = None
    error = None
    start = request.GET.get('start_date')
    end = request.GET.get('end_date')
    borough = request.GET.get('borough')
    room_type = request.GET.get('room_type')
    if start and end:
        try:
            start_date = datetime.strptime(start, "%Y-%m-%d").date()
            end_date = datetime.strptime(end, "%Y-%m-%d").date()
        except ValueError:
            error = "Invalid dates."
        else:
            if end_date <= start_date:
                error = "The departure date must be after the arrival date."
            else:
                booked = Booking.objects.filter(
                    status="confirmed",
                    start_date__lt=end_date,
                    end_date__gt=start_date,
                ).values_list("room_id", flat=True)
                blocked = UnavailablePeriod.objects.filter(
                    start_date__lte=end_date,
                    end_date__gte=start_date,
                ).values_list("room_id", flat=True)
                rooms = (Room.objects
                         .exclude(status__in=["under_maintenance", "unavailable"])
                         .exclude(id__in=booked)
                         .exclude(id__in=blocked))
                if borough:
                    rooms = rooms.filter(residence__borough__contains=borough)
                if room_type:
                    rooms = rooms.filter(room_type__contains=room_type)
    return render(request, 'availability.html', {'rooms': rooms, 'error': error})