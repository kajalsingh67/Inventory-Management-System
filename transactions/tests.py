from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from products.models import Category, Product
from suppliers.models import Supplier
from customers.models import Customer
from warehouses.models import Warehouse, WarehouseStock
from transactions.models import Purchase, PurchaseItem, Sale, SaleItem


class TransactionTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="transactiontester",
            password="TestPass123!"
        )

        self.category = Category.objects.create(name="Transaction Category")

        self.product = Product.objects.create(
            name="Transaction Laptop",
            sku="TRANS-LAP-001",
            category=self.category,
            purchase_price=30000,
            selling_price=35000,
            minimum_stock=5
        )

        self.supplier = Supplier.objects.create(
            name="Transaction Supplier"
        )

        self.customer = Customer.objects.create(
            name="Transaction Customer"
        )

        self.warehouse = Warehouse.objects.create(
            name="Transaction Warehouse",
            code="TRANS-WH-001"
        )

        self.client.login(
            username="transactiontester",
            password="TestPass123!"
        )

    def test_purchase_list_loads(self):
        response = self.client.get(
            reverse("transactions:purchase_list")
        )
        self.assertEqual(response.status_code, 200)

    def test_purchase_create_page_loads(self):
        response = self.client.get(
            reverse("transactions:purchase_create")
        )
        self.assertEqual(response.status_code, 200)

    def test_sale_list_loads(self):
        response = self.client.get(
            reverse("transactions:sale_list")
        )
        self.assertEqual(response.status_code, 200)

    def test_sale_create_page_loads(self):
        response = self.client.get(
            reverse("transactions:sale_create")
        )
        self.assertEqual(response.status_code, 200)

    def test_purchase_and_sale_require_login(self):
        self.client.logout()

        purchase_response = self.client.get(
            reverse("transactions:purchase_list")
        )

        sale_response = self.client.get(
            reverse("transactions:sale_list")
        )

        self.assertEqual(purchase_response.status_code, 302)
        self.assertEqual(sale_response.status_code, 302)

    def test_purchase_item_total_calculation(self):
        purchase = Purchase.objects.create(
            supplier=self.supplier,
            warehouse=self.warehouse,
            created_by=self.user
        )

        item = PurchaseItem.objects.create(
            purchase=purchase,
            product=self.product,
            quantity=2,
            unit_price=Decimal("100.00"),
            discount=Decimal("10.00"),
            tax_rate=Decimal("18.00")
        )

        self.assertEqual(item.subtotal, Decimal("200.00"))
        self.assertEqual(item.line_total, Decimal("224.20"))

    def test_sale_item_total_calculation(self):
        sale = Sale.objects.create(
            customer=self.customer,
            warehouse=self.warehouse,
            created_by=self.user
        )

        item = SaleItem.objects.create(
            sale=sale,
            product=self.product,
            quantity=2,
            unit_price=Decimal("100.00"),
            discount=Decimal("10.00"),
            tax_rate=Decimal("18.00")
        )

        self.assertEqual(item.subtotal, Decimal("200.00"))
        self.assertEqual(item.line_total, Decimal("224.20"))

    def test_purchase_invoice_number_generated(self):
        purchase = Purchase.objects.create(
            supplier=self.supplier,
            warehouse=self.warehouse
        )

        self.assertTrue(purchase.invoice_number.startswith("PUR-"))

    def test_sale_invoice_number_generated(self):
        sale = Sale.objects.create(
            customer=self.customer,
            warehouse=self.warehouse
        )

        self.assertTrue(sale.invoice_number.startswith("SAL-"))

    def test_purchase_detail_page_loads(self):
        purchase = Purchase.objects.create(
            supplier=self.supplier,
            warehouse=self.warehouse
        )

        response = self.client.get(
            reverse("transactions:purchase_detail", args=[purchase.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_sale_detail_page_loads(self):
        sale = Sale.objects.create(
            customer=self.customer,
            warehouse=self.warehouse
        )

        response = self.client.get(
            reverse("transactions:sale_detail", args=[sale.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_purchase_payment_status(self):
        purchase = Purchase.objects.create(
            supplier=self.supplier,
            warehouse=self.warehouse,
            amount_paid=Decimal("100.00")
        )

        PurchaseItem.objects.create(
            purchase=purchase,
            product=self.product,
            quantity=2,
            unit_price=Decimal("100.00")
        )

        self.assertEqual(purchase.grand_total, Decimal("200.00"))
        self.assertEqual(purchase.balance_due, Decimal("100.00"))

    def test_sale_payment_status(self):
        sale = Sale.objects.create(
            customer=self.customer,
            warehouse=self.warehouse,
            amount_paid=Decimal("200.00")
        )

        SaleItem.objects.create(
            sale=sale,
            product=self.product,
            quantity=2,
            unit_price=Decimal("100.00")
        )

        self.assertEqual(sale.grand_total, Decimal("200.00"))
        self.assertEqual(sale.balance_due, Decimal("0.00"))

