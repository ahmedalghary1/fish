from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from core import views as core_views


handler403 = "core.views.permission_denied_view"
handler404 = "core.views.not_found_view"
handler500 = "core.views.server_error_view"


urlpatterns = [
    path("admin/", admin.site.urls),
    path("admin-panel/", include("admin_panel.urls")),
    path("auth/", include("accounts.urls")),
    path("", include("dashboard.urls")),
    path("suppliers/", include("suppliers.urls")),
    path("customers/", include("customers.urls")),
    path("owners/", include("owners.urls")),
    path("inventory/", include("inventory.urls")),
    path("expenses/", include("expenses.urls")),
    path("vouchers/", include("vouchers.urls")),
    path("invoices/", include("invoices.urls")),
    path("journal/", include("accounting.urls")),
    path("reports/", include("reports.urls")),
    path("api/parties/<str:party_type>/<int:pk>/", core_views.party_lookup, name="party-lookup"),
    path("health/", core_views.health_check, name="health-check"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
