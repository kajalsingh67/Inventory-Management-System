from django.contrib import admin
from products.models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name", "sku", "category", "supplier",
        "purchase_price", "selling_price", "minimum_stock", "is_active"
    )
    list_filter = ("category", "is_active", "unit")
    search_fields = ("name", "sku", "barcode")
    list_select_related = ("category", "supplier")
    list_per_page = 25
