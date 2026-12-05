from django.contrib import admin
from transactions.models import Purchase, PurchaseItem, Sale, SaleItem


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number", "supplier", "warehouse",
        "purchase_date", "payment_status", "created_by"
    )
    search_fields = ("invoice_number", "supplier__name")
    list_filter = ("payment_status", "purchase_date")
    inlines = [PurchaseItemInline]


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number", "customer", "warehouse",
        "sale_date", "payment_status", "created_by"
    )
    search_fields = ("invoice_number", "customer__name")
    list_filter = ("payment_status", "sale_date")
    inlines = [SaleItemInline]
