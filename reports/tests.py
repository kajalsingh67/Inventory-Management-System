from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from products.models import Category, Product
from suppliers.models import Supplier
from customers.models import Customer
from warehouses.models import Warehouse, WarehouseStock
from transactions.models import Purchase, PurchaseItem, Sale, SaleItem


class ReportsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="reporttester",
            password="TestPass123!"
        )

        self.category = Category.objects.create(
            name="Report Category"
        )

        self.product = Product.objects.create(
            name="Report Laptop",
            sku="REPORT-001",
            category=self.category,
            purchase_price=30000,
            selling_price=35000,
            minimum_stock=5
        )

        self.supplier = Supplier.objects.create(
            name="Report Supplier"
        )

        self.customer = Customer.objects.create(
            name="Report Customer"
        )

        self.warehouse = Warehouse.objects.create(
            name="Report Warehouse",
            code="REPORT-WH"
        )

        self.stock = WarehouseStock.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            quantity=3
        )

        self.purchase = Purchase.objects.create(
            supplier=self.supplier,
            warehouse=self.warehouse,
            purchase_date=date(2026, 12, 1),
            amount_paid=Decimal("100.00")
        )

        PurchaseItem.objects.create(
            purchase=self.purchase,
            product=self.product,
            quantity=2,
            unit_price=Decimal("100.00")
        )

        self.sale = Sale.objects.create(
            customer=self.customer,
            warehouse=self.warehouse,
            sale_date=date(2026, 12, 2),
            amount_paid=Decimal("150.00")
        )

        SaleItem.objects.create(
            sale=self.sale,
            product=self.product,
            quantity=2,
            unit_price=Decimal("100.00")
        )

        self.client.login(
            username="reporttester",
            password="TestPass123!"
        )

    def test_report_dashboard_loads(self):
        response = self.client.get(
            reverse("reports:dashboard")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["sales_count"], 1)
        self.assertEqual(response.context["purchase_count"], 1)

    def test_sales_report_loads(self):
        response = self.client.get(
            reverse("reports:sales")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["report_count"], 1)

    def test_purchase_report_loads(self):
        response = self.client.get(
            reverse("reports:purchases")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["report_count"], 1)

    def test_stock_report_loads(self):
        response = self.client.get(
            reverse("reports:stock")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_quantity"], 3)

    def test_low_stock_report_loads(self):
        response = self.client.get(
            reverse("reports:low_stock")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_products"], 1)

    def test_sales_date_filter(self):
        response = self.client.get(
            reverse("reports:sales"),
            {
                "date_from": "2026-12-02",
                "date_to": "2026-12-02"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["report_count"], 1)

    def test_purchase_date_filter(self):
        response = self.client.get(
            reverse("reports:purchases"),
            {
                "date_from": "2026-12-01",
                "date_to": "2026-12-01"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["report_count"], 1)

    def test_reports_require_login(self):
        self.client.logout()

        report_urls = [
            "reports:dashboard",
            "reports:sales",
            "reports:purchases",
            "reports:stock",
            "reports:low_stock",
        ]

        for url_name in report_urls:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 302)

