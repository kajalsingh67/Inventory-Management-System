from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, Value, IntegerField
from django.db.models.functions import Coalesce
from django.shortcuts import render
from django.utils.dateparse import parse_date

from transactions.models import Sale, Purchase
from products.models import Product
from warehouses.models import WarehouseStock


def get_date_filters(request, queryset, field):
    date_from = parse_date(request.GET.get("date_from", ""))
    date_to = parse_date(request.GET.get("date_to", ""))

    if date_from:
        queryset = queryset.filter(**{f"{field}__gte": date_from})

    if date_to:
        queryset = queryset.filter(**{f"{field}__lte": date_to})

    return queryset, date_from, date_to


@login_required
def report_dashboard(request):
    context = {
        "sales_count": Sale.objects.count(),
        "purchase_count": Purchase.objects.count(),
        "products_count": Product.objects.filter(is_active=True).count(),
        "low_stock_count": Product.objects.filter(
            is_active=True
        ).annotate(
            current_stock=Coalesce(
                Sum("stock_records__quantity"),
                Value(0),
                output_field=IntegerField()
            )
        ).filter(current_stock__lte=F("minimum_stock")).count(),
    }
    return render(request, "reports/dashboard.html", context)


@login_required
def sales_report(request):
    sales = Sale.objects.select_related(
        "customer", "warehouse"
    ).prefetch_related("items")

    sales, date_from, date_to = get_date_filters(
        request, sales, "sale_date"
    )

    total_amount = sum((sale.grand_total for sale in sales), 0)
    total_paid = sum((sale.amount_paid for sale in sales), 0)

    return render(request, "reports/sales_report.html", {
        "sales": sales,
        "total_amount": total_amount,
        "total_paid": total_paid,
        "date_from": date_from,
        "date_to": date_to,
        "report_count": sales.count(),
    })


@login_required
def purchase_report(request):
    purchases = Purchase.objects.select_related(
        "supplier", "warehouse"
    ).prefetch_related("items")

    purchases, date_from, date_to = get_date_filters(
        request, purchases, "purchase_date"
    )

    total_amount = sum(
        (purchase.grand_total for purchase in purchases), 0
    )
    total_paid = sum(
        (purchase.amount_paid for purchase in purchases), 0
    )

    return render(request, "reports/purchase_report.html", {
        "purchases": purchases,
        "total_amount": total_amount,
        "total_paid": total_paid,
        "date_from": date_from,
        "date_to": date_to,
        "report_count": purchases.count(),
    })


@login_required
def stock_report(request):
    stocks = WarehouseStock.objects.select_related(
        "product", "warehouse", "product__category"
    ).order_by("product__name")

    return render(request, "reports/stock_report.html", {
        "stocks": stocks,
        "total_records": stocks.count(),
        "total_quantity": stocks.aggregate(
            total=Sum("quantity")
        )["total"] or 0,
    })


@login_required
def low_stock_report(request):
    products = Product.objects.filter(is_active=True).annotate(
        current_stock=Coalesce(
            Sum("stock_records__quantity"),
            Value(0),
            output_field=IntegerField()
        )
    ).filter(
        current_stock__lte=F("minimum_stock")
    ).select_related("category").order_by("name")

    return render(request, "reports/low_stock_report.html", {
        "products": products,
        "total_products": products.count(),
    })
