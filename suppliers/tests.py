from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from suppliers.models import Supplier


class SupplierTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="suppliertester",
            password="TestPass123!"
        )

        self.supplier = Supplier.objects.create(
            name="ABC Traders",
            contact_person="Rahul Sharma",
            email="abc@example.com",
            phone="9876543210"
        )

    def test_supplier_list_requires_login(self):
        response = self.client.get(reverse("suppliers:supplier_list"))
        self.assertEqual(response.status_code, 302)

    def test_supplier_list_loads(self):
        self.client.login(username="suppliertester", password="TestPass123!")
        response = self.client.get(reverse("suppliers:supplier_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ABC Traders")

    def test_supplier_search(self):
        self.client.login(username="suppliertester", password="TestPass123!")
        response = self.client.get(
            reverse("suppliers:supplier_list"),
            {"q": "Rahul"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ABC Traders")

    def test_supplier_create_page_loads(self):
        self.client.login(username="suppliertester", password="TestPass123!")
        response = self.client.get(reverse("suppliers:supplier_create"))

        self.assertEqual(response.status_code, 200)

    def test_supplier_update_page_loads(self):
        self.client.login(username="suppliertester", password="TestPass123!")
        response = self.client.get(
            reverse("suppliers:supplier_update", args=[self.supplier.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_supplier_delete_page_loads(self):
        self.client.login(username="suppliertester", password="TestPass123!")
        response = self.client.get(
            reverse("suppliers:supplier_delete", args=[self.supplier.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_supplier_delete_post(self):
        self.client.login(username="suppliertester", password="TestPass123!")
        response = self.client.post(
            reverse("suppliers:supplier_delete", args=[self.supplier.pk])
        )

        self.assertRedirects(response, reverse("suppliers:supplier_list"))
        self.assertFalse(
            Supplier.objects.filter(pk=self.supplier.pk).exists()
        )
