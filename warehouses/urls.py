from django.urls import path
from warehouses import views

app_name = "warehouses"

urlpatterns = [
    path("", views.warehouse_list, name="warehouse_list"),
    path("add/", views.warehouse_create, name="warehouse_create"),
    path("<int:pk>/edit/", views.warehouse_update, name="warehouse_update"),
    path("<int:pk>/delete/", views.warehouse_delete, name="warehouse_delete"),
    path("<int:pk>/stock/", views.warehouse_stock, name="warehouse_stock"),

    path("stock/adjust/", views.stock_adjustment, name="stock_adjustment"),
    path("stock/transfer/", views.stock_transfer, name="stock_transfer"),
    path("movements/", views.movement_list, name="movement_list"),
]
