from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, Residence
from .forms import RoomForm, ResidenceForm


# ---------- Rooms ----------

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
    return render(request, 'room_list.html', {'rooms': rooms})


def room_add(request):
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('room_list')
    else:
        form = RoomForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add room',
                                         'cancel_url': 'room_list'})


def room_edit(request, pk):
    room = get_object_or_404(Room, id=pk)
    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect('room_list')
    else:
        form = RoomForm(instance=room)
    return render(request, 'form.html', {'form': form, 'title': 'Edit room',
                                         'cancel_url': 'room_list'})


def room_delete(request, pk):
    room = get_object_or_404(Room, id=pk)
    if request.method == 'POST':
        room.delete()
        return redirect('room_list')
    return render(request, 'confirm_delete.html', {'object': room,
                                                   'cancel_url': 'room_list'})


# ---------- Residences ----------

def residence_list(request):
    residences = Residence.objects.all()
    query = request.GET.get('search')
    if query:
        residences = residences.filter(name__contains=query)
    return render(request, 'residence_list.html', {'residences': residences})


def residence_add(request):
    if request.method == 'POST':
        form = ResidenceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('residence_list')
    else:
        form = ResidenceForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add residence',
                                         'cancel_url': 'residence_list'})


def residence_edit(request, pk):
    residence = get_object_or_404(Residence, id=pk)
    if request.method == 'POST':
        form = ResidenceForm(request.POST, instance=residence)
        if form.is_valid():
            form.save()
            return redirect('residence_list')
    else:
        form = ResidenceForm(instance=residence)
    return render(request, 'form.html', {'form': form, 'title': 'Edit residence',
                                         'cancel_url': 'residence_list'})


def residence_delete(request, pk):
    residence = get_object_or_404(Residence, id=pk)
    if request.method == 'POST':
        residence.delete()
        return redirect('residence_list')
    return render(request, 'confirm_delete.html', {'object': residence,
                                                   'cancel_url': 'residence_list'})