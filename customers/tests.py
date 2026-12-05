from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from customers.models import Customer


class CustomerTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="customertester",
            password="TestPass123!"
        )

        self.customer = Customer.objects.create(
            name="Rahul Enterprises",
            email="rahul@example.com",
            phone="9876543210",
            tax_number="TAX-001"
        )

    def test_customer_list_requires_login(self):
        response = self.client.get(reverse("customers:customer_list"))
        self.assertEqual(response.status_code, 302)

    def test_customer_list_loads(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.get(reverse("customers:customer_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rahul Enterprises")

    def test_customer_search(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.get(
            reverse("customers:customer_list"),
            {"q": "Rahul"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rahul Enterprises")

    def test_customer_create_page_loads(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.get(reverse("customers:customer_create"))

        self.assertEqual(response.status_code, 200)

    def test_customer_update_page_loads(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.get(
            reverse("customers:customer_update", args=[self.customer.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_customer_delete_page_loads(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.get(
            reverse("customers:customer_delete", args=[self.customer.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_customer_detail_page_loads(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.get(
            reverse("customers:customer_detail", args=[self.customer.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rahul Enterprises")

    def test_customer_delete_post(self):
        self.client.login(username="customertester", password="TestPass123!")
        response = self.client.post(
            reverse("customers:customer_delete", args=[self.customer.pk])
        )

        self.assertRedirects(response, reverse("customers:customer_list"))
        self.assertFalse(
            Customer.objects.filter(pk=self.customer.pk).exists()
        )
