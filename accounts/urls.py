from django.urls import path
from accounts import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),

    path("notifications/", views.notifications, name="notifications"),

    path(
        "notifications/<int:pk>/read/",
        views.mark_notification_read,
        name="mark_notification_read"
    ),

    path("activity-logs/", views.activity_logs, name="activity_logs"),
]
