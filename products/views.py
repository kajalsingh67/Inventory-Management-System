from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404

from products.models import Product, Category
from products.forms import ProductForm, CategoryForm
from accounts.activity import log_activity


def record_activity(request, action, description, model_name, object_id):
    log_activity(
        user=request.user,
        action=action,
        description=description,
        model_name=model_name,
        object_id=object_id,
        ip_address=request.META.get("REMOTE_ADDR"),
    )


def get_product_blockers(product):
    """Records that make deleting this product unsafe: (label, count) pairs."""
    checks = [
        ("warehouse stock record(s)", product.stock_records.count()),
        ("stock movement(s)", product.stock_movements.count()),
        ("purchase item(s)", product.purchaseitem_set.count()),
        ("sale item(s)", product.saleitem_set.count()),
    ]
    return [(label, count) for label, count in checks if count]


# ======================= PRODUCTS =======================

@login_required
def product_list(request):
    products = Product.objects.select_related(
        "category", "supplier"
    ).prefetch_related("stock_records").all()

    search = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    status = request.GET.get("status", "")

    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(sku__icontains=search) |
            Q(barcode__icontains=search)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    if status == "active":
        products = products.filter(is_active=True)
    elif status == "inactive":
        products = products.filter(is_active=False)

    paginator = Paginator(products, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "products/product_list.html", {
        "page_obj": page_obj,
        "categories": Category.objects.filter(is_active=True),
        "search": search,
        "selected_category": category_id,
        "selected_status": status,
    })


@login_required
def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related("category", "supplier").prefetch_related("stock_records"),
        pk=pk,
    )

    return render(request, "products/product_detail.html", {
        "product": product,
        "stock_records": product.stock_records.select_related("warehouse"),
        "movements": product.stock_movements.select_related("warehouse")[:8],
    })


@login_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        product = form.save()

        record_activity(
            request, "Product Created",
            f"Product {product.name} added successfully.",
            "Product", product.pk
        )

        messages.success(request, f"{product.name} added successfully.")
        return redirect("products:product_list")

    return render(request, "products/product_form.html", {
        "form": form,
        "page_title": "Add Product",
    })


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(
        request.POST or None,
        request.FILES or None,
        instance=product
    )

    if request.method == "POST" and form.is_valid():
        product = form.save()

        record_activity(
            request, "Product Updated",
            f"Product {product.name} updated successfully.",
            "Product", product.pk
        )

        messages.success(request, "Product updated successfully.")
        return redirect("products:product_list")

    return render(request, "products/product_form.html", {
        "form": form,
        "page_title": "Edit Product",
        "product": product,
    })


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    blockers = get_product_blockers(product)

    if request.method == "POST":
        if blockers:
            messages.error(
                request,
                f"{product.name} cannot be deleted because it is used in your "
                "inventory records. Mark it as Inactive instead."
            )
            return redirect("products:product_detail", pk=product.pk)

        name = product.name
        product_id = product.pk

        try:
            product.delete()

            record_activity(
                request, "Product Deleted",
                f"Product {name} deleted successfully.",
                "Product", product_id
            )

            messages.success(request, f"{name} deleted successfully.")
        except ProtectedError:
            messages.error(
                request,
                "This product has linked records and cannot be deleted."
            )

        return redirect("products:product_list")

    return render(request, "products/product_confirm_delete.html", {
        "product": product,
        "blockers": blockers,
    })


# ======================= CATEGORIES =======================

@login_required
def category_list(request):
    categories = Category.objects.annotate(
    products_count=Count("products")
).order_by("name")
    search = request.GET.get("q", "").strip()

    if search:
        categories = categories.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    paginator = Paginator(categories, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "products/category_list.html", {
        "page_obj": page_obj,
        "search": search,
    })


@login_required
def category_create(request):
    form = CategoryForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        category = form.save()

        record_activity(
            request, "Category Created",
            f"Category {category.name} created successfully.",
            "Category", category.pk
        )

        messages.success(request, f"{category.name} category created.")
        return redirect("products:category_list")

    return render(request, "products/category_form.html", {
        "form": form,
        "page_title": "Add Category",
    })


@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=category)

    if request.method == "POST" and form.is_valid():
        category = form.save()

        record_activity(
            request, "Category Updated",
            f"Category {category.name} updated successfully.",
            "Category", category.pk
        )

        messages.success(request, "Category updated successfully.")
        return redirect("products:category_list")

    return render(request, "products/category_form.html", {
        "form": form,
        "page_title": "Edit Category",
    })


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    products_count = category.products.count()

    if request.method == "POST":
        if products_count:
            messages.error(
                request,
                f"{category.name} contains {products_count} product(s) and cannot be deleted."
            )
            return redirect("products:category_list")

        name = category.name
        category_id = category.pk

        try:
            category.delete()

            record_activity(
                request, "Category Deleted",
                f"Category {name} deleted successfully.",
                "Category", category_id
            )

            messages.success(request, f"{name} category deleted.")
        except ProtectedError:
            messages.error(
                request,
                "This category contains products and cannot be deleted."
            )

        return redirect("products:category_list")

    return render(request, "products/category_confirm_delete.html", {
        "category": category,
        "products_count": products_count,
    })