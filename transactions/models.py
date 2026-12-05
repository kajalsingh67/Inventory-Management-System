import uuid
from decimal import Decimal

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator


class Purchase(models.Model):
    PAYMENT_STATUS = [
        ("pending", "Pending"),
        ("partial", "Partially Paid"),
        ("paid", "Paid"),
    ]

    invoice_number = models.CharField(max_length=50, unique=True, blank=True)
    supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.PROTECT,
        related_name="purchases"
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse",
        on_delete=models.PROTECT,
        related_name="purchases"
    )
    purchase_date = models.DateField(default=timezone.localdate)
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="pending"
    )
    payment_method = models.CharField(max_length=50, blank=True)
    amount_paid = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = (
                f"PUR-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
            )
        super().save(*args, **kwargs)

    @property
    def grand_total(self):
        return sum(
            (item.line_total for item in self.items.all()),
            Decimal("0.00")
        )

    @property
    def balance_due(self):
        return self.grand_total - self.amount_paid

    def __str__(self):
        return self.invoice_number


class PurchaseItem(models.Model):
    purchase = models.ForeignKey(
        Purchase,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        "products.Product",
        on_delete=models.PROTECT
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )
    discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal("0.00"))]
    )

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    @property
    def line_total(self):
        taxable = max(self.subtotal - self.discount, Decimal("0.00"))
        return taxable + (taxable * self.tax_rate / Decimal("100"))

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"


class Sale(models.Model):
    PAYMENT_STATUS = [
        ("pending", "Pending"),
        ("partial", "Partially Paid"),
        ("paid", "Paid"),
    ]

    invoice_number = models.CharField(max_length=50, unique=True, blank=True)
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sales"
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse",
        on_delete=models.PROTECT,
        related_name="sales"
    )
    sale_date = models.DateField(default=timezone.localdate)
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="pending"
    )
    payment_method = models.CharField(max_length=50, blank=True)
    amount_paid = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = (
                f"SAL-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
            )
        super().save(*args, **kwargs)

    @property
    def grand_total(self):
        return sum(
            (item.line_total for item in self.items.all()),
            Decimal("0.00")
        )

    @property
    def balance_due(self):
        return self.grand_total - self.amount_paid

    def __str__(self):
        return self.invoice_number


class SaleItem(models.Model):
    sale = models.ForeignKey(
        Sale,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        "products.Product",
        on_delete=models.PROTECT
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )
    discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal("0.00"))]
    )

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    @property
    def line_total(self):
        taxable = max(self.subtotal - self.discount, Decimal("0.00"))
        return taxable + (taxable * self.tax_rate / Decimal("100"))

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"
