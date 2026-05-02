from django.urls import path

from .views import (
    SalesInvoiceDeleteView,
    SalesInvoiceDetailView,
    SalesInvoiceFormView,
    SalesInvoiceListView,
    SalesInvoicePrintView,
)


app_name = "invoices"

urlpatterns = [
    path("", SalesInvoiceListView.as_view(), name="list"),
    path("create/", SalesInvoiceFormView.as_view(), name="create"),
    path("<int:pk>/", SalesInvoiceDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", SalesInvoiceFormView.as_view(), name="update"),
    path("<int:pk>/delete/", SalesInvoiceDeleteView.as_view(), name="delete"),
    path("<int:pk>/print/", SalesInvoicePrintView.as_view(), name="print"),
]
