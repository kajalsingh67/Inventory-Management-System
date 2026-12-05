from django.contrib import admin
from accounts.models import Profile, ActivityLog, Notification


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "created_at")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email", "phone")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "model_name", "created_at")
    list_filter = ("action", "model_name", "created_at")
    search_fields = ("description", "user__username")
    readonly_fields = (
        "user", "action", "model_name", "object_id",
        "description", "ip_address", "created_at"
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "level", "is_read", "created_at")
    list_filter = ("level", "is_read", "created_at")
    search_fields = ("title", "message", "user__username")
