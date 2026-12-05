from accounts.models import Notification


def create_notification(user, title, message, level="info"):
    if user and user.is_authenticated:
        return Notification.objects.create(
            user=user,
            title=title,
            message=message,
            level=level,
        )
    return None
