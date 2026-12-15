from .models import ActionLog


def log_action(request, action, obj):
    """Record who did what. Call it from any view that changes data."""
    ActionLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        action=action,
        model_name=obj.__class__.__name__,
        object_repr=str(obj)[:200],
    )