from accounts.models import ActivityLog


def log_activity(
    user,
    action,
    description="",
    model_name="",
    object_id="",
    ip_address=None
):
    return ActivityLog.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        action=action,
        description=description,
        model_name=model_name,
        object_id=str(object_id) if object_id else "",
        ip_address=ip_address,
    )
