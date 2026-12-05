from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from products.models import Category, Product

User = get_user_model()


class ProductsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="producttester",
            password="TestPass123!"
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.product = Product.objects.create(
            name="Test Laptop",
            sku="TEST-LAP-001",
            category=self.category,
            purchase_price=30000,
            selling_price=35000,
            minimum_stock=5
        )

    def test_product_list_requires_login(self):
        response = self.client.get(
            reverse("products:product_list")
        )
        self.assertEqual(response.status_code, 302)

    def test_product_list_loads(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("products:product_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")

    def test_product_search(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("products:product_list"),
            {"q": "Laptop"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")

    def test_category_list_loads(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("products:category_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Electronics")

    def test_product_create_page_loads(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("products:product_create")
        )

        self.assertEqual(response.status_code, 200)

    def test_category_create_page_loads(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("products:category_create")
        )

        self.assertEqual(response.status_code, 200)

    def test_product_edit_page_loads(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse(
                "products:product_update",
                args=[self.product.pk]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_category_edit_page_loads(self):
        self.client.login(
            username="producttester",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse(
                "products:category_update",
                args=[self.category.pk]
            )
        )

        self.assertEqual(response.status_code, 200)
