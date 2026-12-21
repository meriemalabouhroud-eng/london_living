import math
from datetime import datetime
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from accounts.decorators import role_required
from accounts.utils import log_action
from .models import (Room, Residence, Building, AccommodationType,
                     Pricing, RoomStatusHistory)
from .forms import (RoomForm, ResidenceForm, BuildingForm,
                    AccommodationTypeForm, PricingForm)

# Roles allowed to manage the reference tables
MANAGERS = ("Residence Manager",)
STAFF = ("Residence Manager", "Accommodation Officer")


# ---------- Rooms ----------

@login_required
def room_list(request):
    rooms = Room.objects.all()
    borough = request.GET.get('borough')
    room_type = request.GET.get('room_type')
    max_rate = request.GET.get('max_rate')
    if borough:
        rooms = rooms.filter(residence__borough__contains=borough)
    if room_type:
        rooms = rooms.filter(room_type__contains=room_type)
    if max_rate:
        rooms = rooms.filter(weekly_rate__lte=max_rate)
    can_manage = (request.user.is_superuser or
                  request.user.groups.filter(name__in=MANAGERS).exists())
    return render(request, 'room_list.html', {'rooms': rooms, 'can_manage': can_manage})


@role_required(*MANAGERS)
def room_add(request):
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES)
        if form.is_valid():
            room = form.save()
            RoomStatusHistory.objects.create(room=room, old_status="",
                                             new_status=room.status,
                                             changed_by=request.user,
                                             note="Room created")
            log_action(request, "create", room)
            return redirect('room_list')
    else:
        form = RoomForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add room',
                                         'cancel_url': 'room_list'})


@role_required(*MANAGERS)
def room_edit(request, pk):
    room = get_object_or_404(Room, id=pk)
    old_status = room.status      # read BEFORE the form modifies the object
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES, instance=room)
        if form.is_valid():
            room = form.save()
            if room.status != old_status:
                RoomStatusHistory.objects.create(room=room, old_status=old_status,
                                                 new_status=room.status,
                                                 changed_by=request.user)
            log_action(request, "update", room)
            return redirect('room_list')
    else:
        form = RoomForm(instance=room)
    return render(request, 'form.html', {'form': form, 'title': 'Edit room',
                                         'cancel_url': 'room_list'})


@role_required(*MANAGERS)
def room_delete(request, pk):
    room = get_object_or_404(Room, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", room)   # log BEFORE deleting
        room.delete()
        return redirect('room_list')
    return render(request, 'confirm_delete.html', {'object': room,
                                                   'cancel_url': 'room_list'})


@role_required("Residence Manager", "Accommodation Officer", "Reception")
def room_history(request, pk):
    room = get_object_or_404(Room, id=pk)
    history = room.status_history.all()
    return render(request, 'room_history.html', {'room': room, 'history': history})


# ---------- Residences ----------

@role_required(*STAFF)
def residence_list(request):
    residences = Residence.objects.all()
    query = request.GET.get('search')
    if query:
        residences = residences.filter(name__contains=query)
    return render(request, 'residence_list.html', {'residences': residences})


@role_required(*MANAGERS)
def residence_add(request):
    if request.method == 'POST':
        form = ResidenceForm(request.POST)
        if form.is_valid():
            residence = form.save()
            log_action(request, "create", residence)
            return redirect('residence_list')
    else:
        form = ResidenceForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add residence',
                                         'cancel_url': 'residence_list'})


@role_required(*MANAGERS)
def residence_edit(request, pk):
    residence = get_object_or_404(Residence, id=pk)
    if request.method == 'POST':
        form = ResidenceForm(request.POST, instance=residence)
        if form.is_valid():
            residence = form.save()
            log_action(request, "update", residence)
            return redirect('residence_list')
    else:
        form = ResidenceForm(instance=residence)
    return render(request, 'form.html', {'form': form, 'title': 'Edit residence',
                                         'cancel_url': 'residence_list'})


@role_required(*MANAGERS)
def residence_delete(request, pk):
    residence = get_object_or_404(Residence, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", residence)
        residence.delete()
        return redirect('residence_list')
    return render(request, 'confirm_delete.html', {'object': residence,
                                                   'cancel_url': 'residence_list'})


# ---------- Buildings ----------

@role_required(*STAFF)
def building_list(request):
    buildings = Building.objects.all()
    query = request.GET.get('search')
    if query:
        buildings = buildings.filter(name__contains=query)
    return render(request, 'building_list.html', {'buildings': buildings})


@role_required(*MANAGERS)
def building_add(request):
    if request.method == 'POST':
        form = BuildingForm(request.POST)
        if form.is_valid():
            building = form.save()
            log_action(request, "create", building)
            return redirect('building_list')
    else:
        form = BuildingForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add building',
                                         'cancel_url': 'building_list'})


@role_required(*MANAGERS)
def building_edit(request, pk):
    building = get_object_or_404(Building, id=pk)
    if request.method == 'POST':
        form = BuildingForm(request.POST, instance=building)
        if form.is_valid():
            building = form.save()
            log_action(request, "update", building)
            return redirect('building_list')
    else:
        form = BuildingForm(instance=building)
    return render(request, 'form.html', {'form': form, 'title': 'Edit building',
                                         'cancel_url': 'building_list'})


@role_required(*MANAGERS)
def building_delete(request, pk):
    building = get_object_or_404(Building, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", building)
        building.delete()
        return redirect('building_list')
    return render(request, 'confirm_delete.html', {'object': building,
                                                   'cancel_url': 'building_list'})


# ---------- Accommodation types ----------

@role_required(*STAFF)
def type_list(request):
    types = AccommodationType.objects.all()
    query = request.GET.get('search')
    if query:
        types = types.filter(name__contains=query)
    return render(request, 'type_list.html', {'types': types})


@role_required(*MANAGERS)
def type_add(request):
    if request.method == 'POST':
        form = AccommodationTypeForm(request.POST)
        if form.is_valid():
            acc_type = form.save()
            log_action(request, "create", acc_type)
            return redirect('type_list')
    else:
        form = AccommodationTypeForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add accommodation type',
                                         'cancel_url': 'type_list'})


@role_required(*MANAGERS)
def type_edit(request, pk):
    acc_type = get_object_or_404(AccommodationType, id=pk)
    if request.method == 'POST':
        form = AccommodationTypeForm(request.POST, instance=acc_type)
        if form.is_valid():
            acc_type = form.save()
            log_action(request, "update", acc_type)
            return redirect('type_list')
    else:
        form = AccommodationTypeForm(instance=acc_type)
    return render(request, 'form.html', {'form': form, 'title': 'Edit accommodation type',
                                         'cancel_url': 'type_list'})


@role_required(*MANAGERS)
def type_delete(request, pk):
    acc_type = get_object_or_404(AccommodationType, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", acc_type)
        acc_type.delete()
        return redirect('type_list')
    return render(request, 'confirm_delete.html', {'object': acc_type,
                                                   'cancel_url': 'type_list'})


# ---------- Pricing ----------

@role_required(*STAFF)
def pricing_list(request):
    prices = Pricing.objects.all()
    query = request.GET.get('search')
    if query:
        prices = prices.filter(residence__name__contains=query)
    return render(request, 'pricing_list.html', {'prices': prices})


@role_required(*MANAGERS)
def pricing_add(request):
    if request.method == 'POST':
        form = PricingForm(request.POST)
        if form.is_valid():
            price = form.save()
            log_action(request, "create", price)
            return redirect('pricing_list')
    else:
        form = PricingForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add price',
                                         'cancel_url': 'pricing_list'})


@role_required(*MANAGERS)
def pricing_edit(request, pk):
    price = get_object_or_404(Pricing, id=pk)
    if request.method == 'POST':
        form = PricingForm(request.POST, instance=price)
        if form.is_valid():
            price = form.save()
            log_action(request, "update", price)
            return redirect('pricing_list')
    else:
        form = PricingForm(instance=price)
    return render(request, 'form.html', {'form': form, 'title': 'Edit price',
                                         'cancel_url': 'pricing_list'})


@role_required(*MANAGERS)
def pricing_delete(request, pk):
    price = get_object_or_404(Pricing, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", price)
        price.delete()
        return redirect('pricing_list')
    return render(request, 'confirm_delete.html', {'object': price,
                                                   'cancel_url': 'pricing_list'})


# ---------- Cost estimate ----------

@login_required
def cost_estimate(request):
    rooms = Room.objects.all()
    result = None
    error = None
    room_id = request.GET.get('room')
    start = request.GET.get('start_date')
    end = request.GET.get('end_date')
    if room_id and start and end:
        room = get_object_or_404(Room, id=room_id)
        try:
            start_date = datetime.strptime(start, "%Y-%m-%d").date()
            end_date = datetime.strptime(end, "%Y-%m-%d").date()
        except ValueError:
            error = "Invalid dates."
        else:
            if end_date <= start_date:
                error = "The end date must be after the start date."
            else:
                price = Pricing.objects.filter(
                    residence=room.residence,
                    accommodation_type=room.accommodation_type,
                    start_date__lte=start_date,
                    end_date__gte=start_date,
                ).first()
                if price:
                    rate, discount, deposit = price.weekly_rate, price.discount_percent, price.deposit
                    source = "Pricing table"
                else:
                    rate, discount, deposit = room.weekly_rate, Decimal(0), Decimal(0)
                    source = "Room reference rate (no price found for these dates)"
                weeks = math.ceil((end_date - start_date).days / 7)
                gross = rate * weeks
                discount_amount = gross * discount / 100
                result = {
                    'room': room, 'weeks': weeks, 'rate': rate, 'source': source,
                    'gross': gross, 'discount_amount': discount_amount,
                    'rent_total': gross - discount_amount, 'deposit': deposit,
                }
    return render(request, 'cost_estimate.html',
                  {'rooms': rooms, 'result': result, 'error': error})