from django.urls import path

from .views import (
    BakshaVoucherDeleteView,
    BakshaVoucherDetailView,
    BakshaVoucherFormView,
    BakshaVoucherListView,
    BakshaVoucherPrintView,
    VoucherDeleteView,
    VoucherDetailView,
    VoucherFormView,
    VoucherListView,
    VoucherPrintView,
)


app_name = "vouchers"

urlpatterns = [
    path("", VoucherListView.as_view(), name="list"),
    path("create/", VoucherFormView.as_view(), name="create"),
    path("baksha/", BakshaVoucherListView.as_view(), name="baksha-list"),
    path("baksha/create/", BakshaVoucherFormView.as_view(), name="baksha-create"),
    path("baksha/<int:pk>/", BakshaVoucherDetailView.as_view(), name="baksha-detail"),
    path("baksha/<int:pk>/edit/", BakshaVoucherFormView.as_view(), name="baksha-update"),
    path("baksha/<int:pk>/delete/", BakshaVoucherDeleteView.as_view(), name="baksha-delete"),
    path("baksha/<int:pk>/print/", BakshaVoucherPrintView.as_view(), name="baksha-print"),
    path("<int:pk>/", VoucherDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", VoucherFormView.as_view(), name="update"),
    path("<int:pk>/delete/", VoucherDeleteView.as_view(), name="delete"),
    path("<int:pk>/print/", VoucherPrintView.as_view(), name="print"),
]
