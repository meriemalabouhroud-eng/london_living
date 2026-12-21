from django.shortcuts import render, redirect, get_object_or_404
from accounts.decorators import role_required
from accounts.utils import log_action
from finance.services import closing_problems
from .models import Inspection
from .forms import InspectionForm

STAFF = ("Residence Manager", "Reception")


def get_problems(inspection):
    # a check-out cannot close the occupancy file while money is unsettled
    if inspection.inspection_type == "check_out" and inspection.booking:
        return closing_problems(inspection.booking)
    return []


@role_required(*STAFF)
def inspection_list(request):
    inspections = Inspection.objects.all()
    query = request.GET.get('search')
    if query:
        inspections = inspections.filter(room__code__contains=query)
    return render(request, 'inspection_list.html', {'inspections': inspections})


@role_required(*STAFF)
def inspection_add(request):
    problems = []
    if request.method == 'POST':
        form = InspectionForm(request.POST)
        if form.is_valid():
            inspection = form.save(commit=False)
            problems = get_problems(inspection)
            if not problems:
                inspection.inspector = request.user
                inspection.save()
                log_action(request, "create", inspection)
                return redirect('inspection_list')
    else:
        form = InspectionForm()
    return render(request, 'form.html', {'form': form, 'title': 'Add inspection',
                                         'cancel_url': 'inspection_list',
                                         'problems': problems})


@role_required(*STAFF)
def inspection_edit(request, pk):
    inspection = get_object_or_404(Inspection, id=pk)
    problems = []
    if request.method == 'POST':
        form = InspectionForm(request.POST, instance=inspection)
        if form.is_valid():
            inspection = form.save(commit=False)
            problems = get_problems(inspection)
            if not problems:
                inspection.save()
                log_action(request, "update", inspection)
                return redirect('inspection_list')
    else:
        form = InspectionForm(instance=inspection)
    return render(request, 'form.html', {'form': form, 'title': 'Edit inspection',
                                         'cancel_url': 'inspection_list',
                                         'problems': problems})


@role_required("Residence Manager")
def inspection_delete(request, pk):
    inspection = get_object_or_404(Inspection, id=pk)
    if request.method == 'POST':
        log_action(request, "delete", inspection)
        inspection.delete()
        return redirect('inspection_list')
    return render(request, 'confirm_delete.html', {'object': inspection,
                                                   'cancel_url': 'inspection_list'})
                                                   