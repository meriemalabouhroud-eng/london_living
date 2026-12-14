from django.shortcuts import render, redirect, get_object_or_404
from accounts.decorators import role_required
from accounts.utils import log_action
from .models import UnavailablePeriod
from .forms import UnavailablePeriodForm

MANAGERS = ("Residence Manager",)
STAFF = ("Residence Manager", "Accommodation Officer")


@role_required(*STAFF)
def unavailable_list(request):
    periods = UnavailablePeriod.objects.all()
    query = request.GET.get('search')
    if query:
        periods = periods.filter(room__code__contains=query)
    return render(request, 'unavailable_list.html', {'periods': periods})


@role_required(*MANAGERS)
def unavailable_add(request):
    if request.method == 'POST':
        form = UnavailablePeriodForm(request.POST)
        if form.is_valid():
            period = form.save()
            log_action(request, "create", period)
            return redirect('unavailable_list')
    else:
        form = UnavailablePeriodForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add unavailable period',
                                         'cancel_url': 'unavailable_list'})


@role_required(*MANAGERS)
def unavailable_edit(request, pk):
    period = get_object_or_404(UnavailablePeriod, id=pk)
    if request.method == 'POST':
        form = UnavailablePeriodForm(request.POST, instance=period)
        if form.is_valid():
            period = form.save()
            log_action(request, "update", period)
            return redirect('unavailable_list')
    else:
        form = UnavailablePeriodForm(instance=period)
    return render(request, 'form.html', {'form': form, 'title': 'Edit unavailable period',
                                         'cancel_url': 'unavailable_list'})


@role_required(*MANAGERS)
def unavailable_delete(request, pk):
    period = get_object_or_404(UnavailablePeriod, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", period)
        period.delete()
        return redirect('unavailable_list')
    return render(request, 'confirm_delete.html', {'object': period,
                                                   'cancel_url': 'unavailable_list'})