from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from accounts.models import Profile, Notification, ActivityLog

User = get_user_model()


class AccountsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="TestPass123!"
        )

    def test_profile_created(self):
        profile = self.user.profile
        
        self.assertEqual(profile.role, "employee")

    def test_login_page_loads(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_notifications_require_login(self):
        response = self.client.get(reverse("accounts:notifications"))
        self.assertEqual(response.status_code, 302)

    def test_notification_marked_as_read(self):
        self.client.login(username="testuser", password="TestPass123!")

        notification = Notification.objects.create(
            user=self.user,
            title="Test Notification",
            message="Testing notification",
            level="info"
        )

        response = self.client.post(
            reverse(
                "accounts:mark_notification_read",
                args=[notification.pk]
            )
        )

        notification.refresh_from_db()

        self.assertTrue(notification.is_read)
        self.assertEqual(response.status_code, 302)

    def test_user_cannot_read_another_users_notification(self):
        another_user = User.objects.create_user(
            username="anotheruser",
            password="TestPass123!"
        )

        notification = Notification.objects.create(
            user=another_user,
            title="Private Notification",
            message="Private message"
        )

        self.client.login(username="testuser", password="TestPass123!")

        response = self.client.post(
            reverse(
                "accounts:mark_notification_read",
                args=[notification.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_activity_logs_require_login(self):
        response = self.client.get(reverse("accounts:activity_logs"))
        self.assertEqual(response.status_code, 302)
