from django.urls import path
from reports import views

app_name = "reports"

urlpatterns = [
    path("", views.report_dashboard, name="dashboard"),
    path("sales/", views.sales_report, name="sales"),
    path("purchases/", views.purchase_report, name="purchases"),
    path("stock/", views.stock_report, name="stock"),
    path("low-stock/", views.low_stock_report, name="low_stock"),
]
