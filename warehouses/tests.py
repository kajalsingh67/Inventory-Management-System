from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.exceptions import ValidationError

from products.models import Category, Product
from warehouses.models import Warehouse, WarehouseStock, StockMovement
from warehouses.services import adjust_stock, transfer_stock


class WarehouseTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="warehousetester",
            password="TestPass123!"
        )

        self.warehouse = Warehouse.objects.create(
            name="Main Warehouse",
            code="WH-001"
        )

        self.destination = Warehouse.objects.create(
            name="Second Warehouse",
            code="WH-002"
        )

        self.category = Category.objects.create(name="Electronics")

        self.product = Product.objects.create(
            name="Test Laptop",
            sku="WH-LAP-001",
            category=self.category,
            purchase_price=30000,
            selling_price=35000,
            minimum_stock=5
        )

    def login_user(self):
        self.client.login(
            username="warehousetester",
            password="TestPass123!"
        )

    def test_warehouse_list_requires_login(self):
        response = self.client.get(reverse("warehouses:warehouse_list"))
        self.assertEqual(response.status_code, 302)

    def test_warehouse_list_loads(self):
        self.login_user()
        response = self.client.get(reverse("warehouses:warehouse_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Main Warehouse")

    def test_warehouse_create_page_loads(self):
        self.login_user()
        response = self.client.get(reverse("warehouses:warehouse_create"))
        self.assertEqual(response.status_code, 200)

    def test_warehouse_update_page_loads(self):
        self.login_user()
        response = self.client.get(
            reverse("warehouses:warehouse_update", args=[self.warehouse.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_warehouse_delete_page_loads(self):
        self.login_user()
        response = self.client.get(
            reverse("warehouses:warehouse_delete", args=[self.warehouse.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_warehouse_stock_page_loads(self):
        self.login_user()
        response = self.client.get(
            reverse("warehouses:warehouse_stock", args=[self.warehouse.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_stock_adjustment_page_loads(self):
        self.login_user()
        response = self.client.get(reverse("warehouses:stock_adjustment"))
        self.assertEqual(response.status_code, 200)

    def test_stock_transfer_page_loads(self):
        self.login_user()
        response = self.client.get(reverse("warehouses:stock_transfer"))
        self.assertEqual(response.status_code, 200)

    def test_movement_list_loads(self):
        self.login_user()
        response = self.client.get(reverse("warehouses:movement_list"))
        self.assertEqual(response.status_code, 200)

    def test_stock_adjustment_increases_quantity(self):
        adjust_stock(
            product=self.product,
            warehouse=self.warehouse,
            quantity=10,
            movement_type="in",
            user=self.user
        )

        stock = WarehouseStock.objects.get(
            product=self.product,
            warehouse=self.warehouse
        )

        self.assertEqual(stock.quantity, 10)
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_stock_adjustment_decreases_quantity(self):
        adjust_stock(
            product=self.product,
            warehouse=self.warehouse,
            quantity=10,
            movement_type="in"
        )

        adjust_stock(
            product=self.product,
            warehouse=self.warehouse,
            quantity=4,
            movement_type="out"
        )

        stock = WarehouseStock.objects.get(
            product=self.product,
            warehouse=self.warehouse
        )

        self.assertEqual(stock.quantity, 6)

    def test_stock_transfer_updates_both_warehouses(self):
        adjust_stock(
            product=self.product,
            warehouse=self.warehouse,
            quantity=10,
            movement_type="in"
        )

        transfer_stock(
            product=self.product,
            source=self.warehouse,
            destination=self.destination,
            quantity=4,
            user=self.user
        )

        source_stock = WarehouseStock.objects.get(
            product=self.product,
            warehouse=self.warehouse
        )

        destination_stock = WarehouseStock.objects.get(
            product=self.product,
            warehouse=self.destination
        )

        self.assertEqual(source_stock.quantity, 6)
        self.assertEqual(destination_stock.quantity, 4)

        self.assertEqual(
            StockMovement.objects.filter(
                movement_type__in=["transfer_in", "transfer_out"]
            ).count(),
            2
        )

    def test_stock_transfer_rejects_same_warehouse(self):
        with self.assertRaises(ValidationError):
            transfer_stock(
                product=self.product,
                source=self.warehouse,
                destination=self.warehouse,
                quantity=2
            )

