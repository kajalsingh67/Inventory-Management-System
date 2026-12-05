from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from warehouses.models import Warehouse, WarehouseStock, StockMovement
from warehouses.forms import WarehouseForm, StockAdjustmentForm, StockTransferForm
from warehouses.services import adjust_stock, transfer_stock


@login_required
def warehouse_list(request):
    query = request.GET.get("q", "")
    warehouses = Warehouse.objects.all()

    if query:
        warehouses = warehouses.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(address__icontains=query)
        )

    paginator = Paginator(warehouses, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "warehouses/warehouse_list.html", {
        "warehouses": page_obj,
        "page_obj": page_obj,
        "query": query,
    })


@login_required
def warehouse_create(request):
    form = WarehouseForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Warehouse created successfully.")
        return redirect("warehouses:warehouse_list")

    return render(request, "warehouses/warehouse_form.html", {
        "form": form,
    })


@login_required
def warehouse_update(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    form = WarehouseForm(request.POST or None, instance=warehouse)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Warehouse updated successfully.")
        return redirect("warehouses:warehouse_list")

    return render(request, "warehouses/warehouse_form.html", {
        "form": form,
        "warehouse": warehouse,
    })


@login_required
def warehouse_delete(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)

    if request.method == "POST":
        try:
            warehouse.delete()
            messages.success(request, "Warehouse deleted successfully.")
        except ProtectedError:
            messages.error(
                request,
                "This warehouse has stock or movement records and cannot be deleted."
            )
        return redirect("warehouses:warehouse_list")

    return render(request, "warehouses/warehouse_confirm_delete.html", {
        "warehouse": warehouse,
    })


@login_required
def warehouse_stock(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    stock_records = WarehouseStock.objects.filter(
        warehouse=warehouse
    ).select_related("product")

    return render(request, "warehouses/warehouse_stock.html", {
        "warehouse": warehouse,
        "stock_records": stock_records,
    })


@login_required
def stock_adjustment(request):
    form = StockAdjustmentForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        try:
            adjust_stock(
                product=form.cleaned_data["product"],
                warehouse=form.cleaned_data["warehouse"],
                quantity=form.cleaned_data["quantity"],
                movement_type=form.cleaned_data["movement_type"],
                user=request.user,
                notes=form.cleaned_data["notes"],
            )
            messages.success(request, "Stock updated successfully.")
            return redirect("warehouses:movement_list")

        except ValidationError as error:
            form.add_error(None, error)

    return render(request, "warehouses/stock_adjustment.html", {
        "form": form,
    })


@login_required
def stock_transfer(request):
    form = StockTransferForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        try:
            transfer_stock(
                product=form.cleaned_data["product"],
                source=form.cleaned_data["source"],
                destination=form.cleaned_data["destination"],
                quantity=form.cleaned_data["quantity"],
                user=request.user,
                notes=form.cleaned_data["notes"],
            )
            messages.success(request, "Stock transferred successfully.")
            return redirect("warehouses:movement_list")

        except ValidationError as error:
            form.add_error(None, error)

    return render(request, "warehouses/stock_transfer.html", {
        "form": form,
    })


@login_required
def movement_list(request):
    query = request.GET.get("q", "")
    movements = StockMovement.objects.select_related(
        "product", "warehouse", "created_by"
    )

    if query:
        movements = movements.filter(
            Q(product__name__icontains=query) |
            Q(product__sku__icontains=query) |
            Q(warehouse__name__icontains=query) |
            Q(reference__icontains=query)
        )

    paginator = Paginator(movements, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "warehouses/movement_list.html", {
        "movements": page_obj,
        "page_obj": page_obj,
        "query": query,
    })

