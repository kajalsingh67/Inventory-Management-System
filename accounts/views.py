from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.db.models import Sum, F, DecimalField, ExpressionWrapper

from accounts.models import Notification, ActivityLog
from products.models import Product, Category
from suppliers.models import Supplier
from customers.models import Customer
from warehouses.models import Warehouse, WarehouseStock, StockMovement
from transactions.models import Purchase, Sale


class CustomLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = "accounts:login"


@login_required
def dashboard(request):
    products = Product.objects.filter(is_active=True)

    low_stock_count = 0

    for product in products:
        if product.total_stock <= product.minimum_stock:
            low_stock_count += 1

    purchases = Purchase.objects.prefetch_related("items")
    sales = Sale.objects.prefetch_related("items")

    purchase_total = sum(
        (purchase.grand_total for purchase in purchases), 0
    )

    sales_total = sum(
        (sale.grand_total for sale in sales), 0
    )

    stock_value_expression = ExpressionWrapper(
        F("quantity") * F("product__purchase_price"),
        output_field=DecimalField(max_digits=14, decimal_places=2)
    )

    stock_value = WarehouseStock.objects.aggregate(
        total=Sum(stock_value_expression)
    )["total"] or 0

    context = {
        "total_products": products.count(),
        "total_categories": Category.objects.filter(is_active=True).count(),
        "total_suppliers": Supplier.objects.filter(is_active=True).count(),
        "total_customers": Customer.objects.filter(is_active=True).count(),
        "total_warehouses": Warehouse.objects.filter(is_active=True).count(),
        "total_stock": WarehouseStock.objects.aggregate(
            total=Sum("quantity")
        )["total"] or 0,
        "low_stock_count": low_stock_count,

        "recent_movements": StockMovement.objects.select_related(
            "product", "warehouse", "created_by"
        )[:8],

        "unread_notifications": Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count(),

        "purchase_total": purchase_total,
        "sales_total": sales_total,
        "stock_value": stock_value,
        "combined_total": purchase_total + sales_total + stock_value,
    }

    return render(request, "dashboard.html", context)


@login_required
def notifications(request):
    items = Notification.objects.filter(user=request.user)

    return render(
        request,
        "accounts/notifications.html",
        {"notifications": items}
    )


@login_required
@require_POST
def mark_notification_read(request, pk):
    notification = get_object_or_404(
        Notification,
        pk=pk,
        user=request.user
    )

    notification.is_read = True
    notification.save(update_fields=["is_read"])

    messages.success(request, "Notification marked as read.")

    return redirect("accounts:notifications")


@login_required
def activity_logs(request):
    logs = ActivityLog.objects.select_related("user").all()[:200]

    return render(
        request,
        "accounts/activity_logs.html",
        {"logs": logs}
    )