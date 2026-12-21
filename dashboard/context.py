from .models import Notification
from .roles import has_role


def navigation(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    return {
        "unread_count": Notification.objects.filter(user=user, is_read=False).count(),
        "nav_manager": has_role(user, "Residence Manager"),
        "nav_officer": has_role(user, "Accommodation Officer", "Residence Manager"),
        "nav_finance": has_role(user, "Finance Officer", "Residence Manager"),
        "nav_student": user.groups.filter(name="Student").exists(),
        "nav_inspector": has_role(user, "Reception", "Residence Manager"),
    }