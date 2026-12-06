import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import Profile


class Command(BaseCommand):
    help = "Create an admin superuser using environment variables."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()

        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")

        if not username or not password:
            raise CommandError(
                "Admin username and password environment variables are required."
            )

        user = User.objects.filter(username=username).first()

        if user:
            if not user.is_superuser:
                raise CommandError(
                    "This username already exists and is not a superuser."
                )
            self.stdout.write(
                self.style.SUCCESS("Admin account already exists.")
            )
        else:
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
            )
            self.stdout.write(
                self.style.SUCCESS("Admin account created successfully.")
            )

        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = "admin"
        profile.save(update_fields=["role"])
