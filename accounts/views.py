from django.shortcuts import render
from .decorators import role_required
from .models import ActionLog


@role_required("Residence Manager")
def log_list(request):
    logs = ActionLog.objects.all()
    query = request.GET.get('search')
    if query:
        logs = logs.filter(user__username__contains=query)
    return render(request, 'log_list.html', {'logs': logs[:200]})