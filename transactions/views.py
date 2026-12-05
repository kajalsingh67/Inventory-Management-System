from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from transactions.models import Purchase, Sale
from transactions.forms import (
    PurchaseForm,
    SaleForm,
    PurchaseItemFormSet,
    SaleItemFormSet,
)
from warehouses.services import adjust_stock
from accounts.activity import log_activity
from accounts.notification_service import create_notification

# --------------------------------------------------
# COMMON HELPERS
# --------------------------------------------------


def set_payment_status(obj):
    total = obj.grand_total

    if obj.amount_paid >= total:
        obj.payment_status = "paid"
    elif obj.amount_paid > 0:
        obj.payment_status = "partial"
    else:
        obj.payment_status = "pending"

    obj.save(update_fields=["payment_status"])


def validate_payment(obj):
    if obj.amount_paid < 0:
        raise ValidationError("Amount paid cannot be negative.")

    if obj.amount_paid > obj.grand_total:
        raise ValidationError("Amount paid cannot exceed invoice total.")


def get_formset_items(formset, parent):
    items = formset.save(commit=False)

    for item in items:
        if item.product_id:
            item.purchase = parent if isinstance(parent, Purchase) else item.purchase
            item.sale = parent if isinstance(parent, Sale) else item.sale

    return items


# --------------------------------------------------
# PURCHASE LIST
# --------------------------------------------------


@login_required
def purchase_list(request):
    query = request.GET.get("q", "")

    purchases = Purchase.objects.select_related(
        "supplier",
        "warehouse",
        "created_by",
    ).order_by("-created_at")

    if query:
        purchases = purchases.filter(
            Q(invoice_number__icontains=query) | Q(supplier__name__icontains=query)
        )

    paginator = Paginator(purchases, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "transactions/purchase_list.html",
        {
            "purchases": page_obj,
            "page_obj": page_obj,
            "query": query,
        },
    )


# --------------------------------------------------
# PURCHASE CREATE
# --------------------------------------------------


@login_required
def purchase_create(request):
    form = PurchaseForm(request.POST or None)
    formset = PurchaseItemFormSet(request.POST or None)

    if request.method == "POST" and form.is_valid() and formset.is_valid():

        items = [item for item in formset.save(commit=False) if item.product_id]

        if not items:
            messages.error(request, "Please add at least one product.")

        else:
            try:
                with transaction.atomic():

                    purchase = form.save(commit=False)
                    purchase.created_by = request.user
                    purchase.save()

                    for item in items:
                        item.purchase = purchase
                        item.save()

                    formset.save_m2m()

                    validate_payment(purchase)

                    for item in items:
                        adjust_stock(
                            product=item.product,
                            warehouse=purchase.warehouse,
                            quantity=item.quantity,
                            movement_type="in",
                            user=request.user,
                            notes=f"Purchase {purchase.invoice_number}",
                        )

                    set_payment_status(purchase)

                    log_activity(
                        user=request.user,
                        action="Purchase Created",
                        description=(
                            f"Purchase {purchase.invoice_number} "
                            "created successfully."
                        ),
                        model_name="Purchase",
                        object_id=purchase.pk,
                    )

                    create_notification(
                        user=request.user,
                        title="Purchase Added",
                        message=(
                            f"Purchase {purchase.invoice_number} "
                            "was created successfully."
                        ),
                        level="success",
                    )

                messages.success(request, "Purchase created and stock updated.")

                return redirect(
                    "transactions:purchase_detail",
                    pk=purchase.pk,
                )

            except ValidationError as error:
                form.add_error(None, error)

    return render(
        request,
        "transactions/purchase_form.html",
        {
            "form": form,
            "formset": formset,
            "title": "Create Purchase",
        },
    )


# --------------------------------------------------
# PURCHASE DETAIL
# --------------------------------------------------


@login_required
def purchase_detail(request, pk):
    purchase = get_object_or_404(
        Purchase.objects.select_related(
            "supplier",
            "warehouse",
            "created_by",
        ).prefetch_related("items__product"),
        pk=pk,
    )

    return render(
        request,
        "transactions/purchase_detail.html",
        {
            "purchase": purchase,
        },
    )


# --------------------------------------------------
# PURCHASE EDIT
# --------------------------------------------------

@login_required
def purchase_edit(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)

    form = PurchaseForm(request.POST or None, instance=purchase)
    formset = PurchaseItemFormSet(
        request.POST or None,
        instance=purchase,
    )

    if request.method == "POST":
        try:
            with transaction.atomic():
                purchase = Purchase.objects.select_for_update().get(pk=pk)

                form = PurchaseForm(request.POST, instance=purchase)
                formset = PurchaseItemFormSet(
                    request.POST,
                    instance=purchase,
                )

                if form.is_valid() and formset.is_valid():

                    active_forms = [
                        item_form
                        for item_form in formset.forms
                        if item_form.cleaned_data
                        and not item_form.cleaned_data.get("DELETE", False)
                        and item_form.cleaned_data.get("product")
                    ]

                    if not active_forms:
                        messages.error(
                            request,
                            "At least one product is required."
                        )
                    else:
                        old_warehouse = purchase.warehouse
                        old_items = list(purchase.items.all())

                        old_totals = {}
                        for item in old_items:
                            old_totals[item.product_id] = (
                                old_totals.get(item.product_id, 0)
                                + item.quantity
                            )

                        updated_purchase = form.save(commit=False)
                        updated_purchase.created_by = purchase.created_by
                        updated_purchase.invoice_number = purchase.invoice_number
                        updated_purchase.save()

                        formset.save()

                        validate_payment(purchase)

                        new_totals = {}
                        products = {}

                        for item in purchase.items.select_related("product"):
                            new_totals[item.product_id] = (
                                new_totals.get(item.product_id, 0)
                                + item.quantity
                            )
                            products[item.product_id] = item.product

                        for item in old_items:
                            products[item.product_id] = item.product

                        if old_warehouse.pk != purchase.warehouse_id:
                            for product_id, quantity in old_totals.items():
                                adjust_stock(
                                    product=products[product_id],
                                    warehouse=old_warehouse,
                                    quantity=quantity,
                                    movement_type="out",
                                    user=request.user,
                                    notes=f"Purchase edit reversal {purchase.invoice_number}",
                                )

                            for product_id, quantity in new_totals.items():
                                adjust_stock(
                                    product=products[product_id],
                                    warehouse=purchase.warehouse,
                                    quantity=quantity,
                                    movement_type="in",
                                    user=request.user,
                                    notes=f"Updated purchase {purchase.invoice_number}",
                                )
                        else:
                            for product_id in set(old_totals) | set(new_totals):
                                difference = (
                                    new_totals.get(product_id, 0)
                                    - old_totals.get(product_id, 0)
                                )

                                if difference:
                                    adjust_stock(
                                        product=products[product_id],
                                        warehouse=purchase.warehouse,
                                        quantity=abs(difference),
                                        movement_type=(
                                            "in" if difference > 0 else "out"
                                        ),
                                        user=request.user,
                                        notes=f"Updated purchase {purchase.invoice_number}",
                                    )

                        set_payment_status(purchase)

                        log_activity(
                            user=request.user,
                            action="Purchase Updated",
                            description=f"Purchase {purchase.invoice_number} updated.",
                            model_name="Purchase",
                            object_id=purchase.pk,
                        )

                        messages.success(
                            request,
                            "Purchase updated successfully."
                        )

                        return redirect(
                            "transactions:purchase_detail",
                            pk=purchase.pk,
                        )

        except ValidationError as error:
            form.add_error(None, error)

    return render(request, "transactions/purchase_form.html", {
        "form": form,
        "formset": formset,
        "title": "Edit Purchase",
        "purchase": purchase,
    })


# --------------------------------------------------
# PURCHASE DELETE
# --------------------------------------------------


@login_required
def purchase_delete(request, pk):
    purchase = get_object_or_404(
        Purchase.objects.select_related("supplier", "warehouse"),
        pk=pk,
    )

    if request.method == "POST":

        try:
            with transaction.atomic():

                purchase = Purchase.objects.select_for_update().get(pk=pk)

                old_items = list(purchase.items.select_related("product"))

                # Remove the stock originally added by this purchase.
                for item in old_items:
                    adjust_stock(
                        product=item.product,
                        warehouse=purchase.warehouse,
                        quantity=item.quantity,
                        movement_type="out",
                        user=request.user,
                        notes=(
                            f"Reversal of deleted purchase "
                            f"{purchase.invoice_number}"
                        ),
                    )

                invoice_number = purchase.invoice_number

                log_activity(
                    user=request.user,
                    action="Purchase Deleted",
                    description=f"Purchase {invoice_number} deleted.",
                    model_name="Purchase",
                    object_id=purchase.pk,
                )

                purchase.delete()

            messages.success(
                request, "Purchase deleted and stock adjusted successfully."
            )

            return redirect("transactions:purchase_list")

        except ValidationError as error:
            messages.error(request, "; ".join(error.messages))

    return render(
        request,
        "transactions/purchase_confirm_delete.html",
        {
            "purchase": purchase,
        },
    )


# --------------------------------------------------
# SALE LIST
# --------------------------------------------------


@login_required
def sale_list(request):
    query = request.GET.get("q", "")

    sales = Sale.objects.select_related(
        "customer",
        "warehouse",
        "created_by",
    ).order_by("-created_at")

    if query:
        sales = sales.filter(
            Q(invoice_number__icontains=query) | Q(customer__name__icontains=query)
        )

    paginator = Paginator(sales, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "transactions/sale_list.html",
        {
            "sales": page_obj,
            "page_obj": page_obj,
            "query": query,
        },
    )


# --------------------------------------------------
# SALE CREATE
# --------------------------------------------------


@login_required
def sale_create(request):
    form = SaleForm(request.POST or None)
    formset = SaleItemFormSet(request.POST or None)

    if request.method == "POST" and form.is_valid() and formset.is_valid():

        items = [
            item
            for item in formset.save(commit=False)
            if item.product_id and not item.DELETE
        ]

        if not items:
            messages.error(request, "Please add at least one product.")

        else:
            try:
                with transaction.atomic():

                    sale = form.save(commit=False)
                    sale.created_by = request.user
                    sale.save()

                    for item in items:
                        item.sale = sale
                        item.save()

                    formset.save_m2m()

                    validate_payment(sale)

                    low_stock_products = []

                    for item in items:
                        previous_stock = item.product.total_stock

                        adjust_stock(
                            product=item.product,
                            warehouse=sale.warehouse,
                            quantity=item.quantity,
                            movement_type="out",
                            user=request.user,
                            notes=f"Sale {sale.invoice_number}",
                        )

                        item.product.refresh_from_db()
                        current_stock = item.product.total_stock

                        if (
                            previous_stock > item.product.minimum_stock
                            and current_stock <= item.product.minimum_stock
                        ):
                            low_stock_products.append((item.product, current_stock))

                    set_payment_status(sale)

                    log_activity(
                        user=request.user,
                        action="Sale Created",
                        description=(
                            f"Sale {sale.invoice_number} created successfully."
                        ),
                        model_name="Sale",
                        object_id=sale.pk,
                    )

                    create_notification(
                        user=request.user,
                        title="Sale Completed",
                        message=(f"Sale {sale.invoice_number} completed successfully."),
                        level="success",
                    )

                    for product, current_stock in low_stock_products:
                        create_notification(
                            user=request.user,
                            title="Low Stock Alert",
                            message=(
                                f"{product.name} has only {current_stock} "
                                f"units remaining."
                            ),
                            level="warning",
                        )

                messages.success(request, "Sale created and stock updated.")

                return redirect(
                    "transactions:sale_detail",
                    pk=sale.pk,
                )

            except ValidationError as error:
                form.add_error(None, error)

    return render(
        request,
        "transactions/sale_form.html",
        {
            "form": form,
            "formset": formset,
            "title": "Create Sale",
        },
    )


# --------------------------------------------------
# SALE DETAIL
# --------------------------------------------------


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(
        Sale.objects.select_related(
            "customer",
            "warehouse",
            "created_by",
        ).prefetch_related("items__product"),
        pk=pk,
    )

    return render(
        request,
        "transactions/sale_detail.html",
        {
            "sale": sale,
        },
    )


# --------------------------------------------------
# SALE EDIT
# --------------------------------------------------


@login_required
def sale_edit(request, pk):
    sale = get_object_or_404(Sale, pk=pk)

    form = SaleForm(
        request.POST or None,
        instance=sale,
    )
    formset = SaleItemFormSet(
        request.POST or None,
        instance=sale,
    )

    if request.method == "POST":
        try:
            with transaction.atomic():
                sale = Sale.objects.select_for_update().get(pk=pk)

                form = SaleForm(request.POST, instance=sale)
                formset = SaleItemFormSet(
                    request.POST,
                    instance=sale,
                )

                if form.is_valid() and formset.is_valid():
                    items = formset.save(commit=False)

                    if not any(
                        form.cleaned_data.get("product")
                        and not form.cleaned_data.get("DELETE")
                        for form in formset.forms
                    ):
                        messages.error(request, "At least one product is required.")
                    else:
                        old_warehouse = sale.warehouse
                        old_items = list(sale.items.select_related("product"))

                        old_totals = {}
                        products = {}

                        for item in old_items:
                            old_totals[item.product_id] = (
                                old_totals.get(item.product_id, 0) + item.quantity
                            )
                            products[item.product_id] = item.product

                        updated_sale = form.save(commit=False)
                        updated_sale.created_by = sale.created_by
                        updated_sale.invoice_number = sale.invoice_number
                        updated_sale.save()

                        for deleted_item in formset.deleted_objects:
                            deleted_item.delete()

                        for item in items:
                            item.sale = sale
                            item.save()
                            products[item.product_id] = item.product

                        formset.save_m2m()

                        validate_payment(sale)

                        new_totals = {}

                        for item in sale.items.select_related("product"):
                            new_totals[item.product_id] = (
                                new_totals.get(item.product_id, 0) + item.quantity
                            )

                        if old_warehouse.pk != sale.warehouse_id:
                            for product_id, quantity in old_totals.items():
                                adjust_stock(
                                    product=products[product_id],
                                    warehouse=old_warehouse,
                                    quantity=quantity,
                                    movement_type="in",
                                    user=request.user,
                                    notes=f"Sale edit reversal {sale.invoice_number}",
                                )

                            for product_id, quantity in new_totals.items():
                                adjust_stock(
                                    product=products[product_id],
                                    warehouse=sale.warehouse,
                                    quantity=quantity,
                                    movement_type="out",
                                    user=request.user,
                                    notes=f"Updated sale {sale.invoice_number}",
                                )
                        else:
                            product_ids = set(old_totals) | set(new_totals)

                            for product_id in product_ids:
                                difference = new_totals.get(
                                    product_id, 0
                                ) - old_totals.get(product_id, 0)

                                if difference:
                                    adjust_stock(
                                        product=products[product_id],
                                        warehouse=sale.warehouse,
                                        quantity=abs(difference),
                                        movement_type=(
                                            "out" if difference > 0 else "in"
                                        ),
                                        user=request.user,
                                        notes=f"Updated sale {sale.invoice_number}",
                                    )

                        set_payment_status(sale)

                        log_activity(
                            user=request.user,
                            action="Sale Updated",
                            description=f"Sale {sale.invoice_number} updated.",
                            model_name="Sale",
                            object_id=sale.pk,
                        )

                        messages.success(
                            request, "Sale updated and stock adjusted successfully."
                        )

                        return redirect(
                            "transactions:sale_detail",
                            pk=sale.pk,
                        )

        except ValidationError as error:
            form.add_error(None, error)

    return render(
        request,
        "transactions/sale_form.html",
        {
            "form": form,
            "formset": formset,
            "title": "Edit Sale",
            "sale": sale,
        },
    )


# --------------------------------------------------
# SALE DELETE
# --------------------------------------------------


@login_required
def sale_delete(request, pk):
    sale = get_object_or_404(
        Sale.objects.select_related("customer", "warehouse"),
        pk=pk,
    )

    if request.method == "POST":

        try:
            with transaction.atomic():

                sale = Sale.objects.select_for_update().get(pk=pk)

                old_items = list(sale.items.select_related("product"))

                # Restore stock sold through this invoice.
                for item in old_items:
                    adjust_stock(
                        product=item.product,
                        warehouse=sale.warehouse,
                        quantity=item.quantity,
                        movement_type="in",
                        user=request.user,
                        notes=(f"Reversal of deleted sale " f"{sale.invoice_number}"),
                    )

                invoice_number = sale.invoice_number

                log_activity(
                    user=request.user,
                    action="Sale Deleted",
                    description=f"Sale {invoice_number} deleted.",
                    model_name="Sale",
                    object_id=sale.pk,
                )

                sale.delete()

            messages.success(request, "Sale deleted and stock restored successfully.")

            return redirect("transactions:sale_list")

        except ValidationError as error:
            messages.error(request, "; ".join(error.messages))

    return render(
        request,
        "transactions/sale_confirm_delete.html",
        {
            "sale": sale,
        },
    )
