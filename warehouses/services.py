from django.db import transaction
from django.db.models import F
from django.core.exceptions import ValidationError

from warehouses.models import Warehouse, WarehouseStock, StockMovement


@transaction.atomic
def adjust_stock(product, warehouse, quantity, movement_type, user=None, notes=""):
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")

    if movement_type not in ["in", "out", "adjustment"]:
        raise ValidationError("Invalid stock movement type.")

    stock, created = WarehouseStock.objects.get_or_create(
        product=product,
        warehouse=warehouse,
        defaults={"quantity": 0}
    )

    stock.refresh_from_db()

    if movement_type == "out" and stock.quantity < quantity:
        raise ValidationError("Insufficient stock in this warehouse.")

    if movement_type == "in":
        WarehouseStock.objects.filter(pk=stock.pk).update(
            quantity=F("quantity") + quantity
        )
    elif movement_type == "out":
        WarehouseStock.objects.filter(
            pk=stock.pk,
            quantity__gte=quantity
        ).update(quantity=F("quantity") - quantity)
    else:
        stock.quantity = quantity
        stock.save(update_fields=["quantity", "updated_at"])

    stock.refresh_from_db()

    return StockMovement.objects.create(
        product=product,
        warehouse=warehouse,
        movement_type=movement_type,
        quantity=quantity,
        created_by=user if getattr(user, "is_authenticated", False) else None,
        notes=notes
    )


@transaction.atomic
def transfer_stock(product, source, destination, quantity, user=None, notes=""):
    if source.pk == destination.pk:
        raise ValidationError("Source and destination warehouses must be different.")

    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")

    source_stock = WarehouseStock.objects.select_for_update().filter(
        product=product,
        warehouse=source
    ).first()

    if not source_stock or source_stock.quantity < quantity:
        raise ValidationError("Insufficient stock in source warehouse.")

    source_stock.quantity -= quantity
    source_stock.save(update_fields=["quantity", "updated_at"])

    destination_stock, created = WarehouseStock.objects.get_or_create(
        product=product,
        warehouse=destination,
        defaults={"quantity": 0}
    )

    destination_stock = WarehouseStock.objects.select_for_update().get(
        pk=destination_stock.pk
    )
    destination_stock.quantity += quantity
    destination_stock.save(update_fields=["quantity", "updated_at"])

    StockMovement.objects.create(
        product=product,
        warehouse=source,
        movement_type="transfer_out",
        quantity=quantity,
        created_by=user if getattr(user, "is_authenticated", False) else None,
        notes=notes
    )

    StockMovement.objects.create(
        product=product,
        warehouse=destination,
        movement_type="transfer_in",
        quantity=quantity,
        created_by=user if getattr(user, "is_authenticated", False) else None,
        notes=notes
    )

    return source_stock, destination_stock


def get_product_total_stock(product):
    return sum(
        WarehouseStock.objects.filter(product=product).values_list(
            "quantity", flat=True
        )
    )
