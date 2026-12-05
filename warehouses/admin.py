from django.contrib import admin
from warehouses.models import Warehouse, WarehouseStock, StockMovement


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "contact_person", "phone", "is_default", "is_active")
    list_filter = ("is_default", "is_active")
    search_fields = ("name", "code", "contact_person")


@admin.register(WarehouseStock)
class WarehouseStockAdmin(admin.ModelAdmin):
    list_display = ("product", "warehouse", "quantity", "updated_at")
    list_filter = ("warehouse",)
    search_fields = ("product__name", "product__sku")
    list_select_related = ("product", "warehouse")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "product", "warehouse", "movement_type",
        "quantity", "created_by", "created_at"
    )
    list_filter = ("movement_type", "warehouse", "created_at")
    search_fields = ("product__name", "product__sku", "reference")
    readonly_fields = (
        "product", "warehouse", "movement_type",
        "quantity", "reference", "notes", "created_by", "created_at"
    )
