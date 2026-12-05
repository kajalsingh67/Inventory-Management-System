from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from accounts.views import dashboard

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard, name="dashboard"),

    path("accounts/", include("accounts.urls")),
    path("products/", include("products.urls")),
    path("suppliers/", include("suppliers.urls")),
    path("customers/", include("customers.urls")),
    path("transactions/", include("transactions.urls")),
    path("warehouses/", include("warehouses.urls")),
    path("reports/", include("reports.urls")),

    path("api/", include("inventory_management.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
