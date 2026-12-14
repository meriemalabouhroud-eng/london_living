from django.shortcuts import render, redirect, get_object_or_404
from accounts.decorators import role_required
from accounts.utils import log_action
from .models import SharedFacility
from .forms import SharedFacilityForm

MANAGERS = ("Residence Manager",)
STAFF = ("Residence Manager", "Accommodation Officer")


@role_required(*STAFF)
def facility_list(request):
    facilities = SharedFacility.objects.all()
    query = request.GET.get('search')
    if query:
        facilities = facilities.filter(name__contains=query)
    return render(request, 'facility_list.html', {'facilities': facilities})


@role_required(*MANAGERS)
def facility_add(request):
    if request.method == 'POST':
        form = SharedFacilityForm(request.POST)
        if form.is_valid():
            facility = form.save()
            log_action(request, "create", facility)
            return redirect('facility_list')
    else:
        form = SharedFacilityForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add shared facility',
                                         'cancel_url': 'facility_list'})


@role_required(*MANAGERS)
def facility_edit(request, pk):
    facility = get_object_or_404(SharedFacility, id=pk)
    if request.method == 'POST':
        form = SharedFacilityForm(request.POST, instance=facility)
        if form.is_valid():
            facility = form.save()
            log_action(request, "update", facility)
            return redirect('facility_list')
    else:
        form = SharedFacilityForm(instance=facility)
    return render(request, 'form.html', {'form': form, 'title': 'Edit shared facility',
                                         'cancel_url': 'facility_list'})


@role_required(*MANAGERS)
def facility_delete(request, pk):
    facility = get_object_or_404(SharedFacility, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", facility)
        facility.delete()
        return redirect('facility_list')
    return render(request, 'confirm_delete.html', {'object': facility,
                                                   'cancel_url': 'facility_list'})
                                                   