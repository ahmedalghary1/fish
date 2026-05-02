from django.urls import path

from .views import (
    CustomerStatementView,
    ExpenseReportView,
    FinancialCenterView,
    InventoryReportView,
    ItemMovementReportView,
    OwnerStatementView,
    ProfitReportView,
    ReportsIndexView,
    SalesReportView,
    SupplierStatementView,
    VoucherReportView,
)


app_name = "reports"

urlpatterns = [
    path("", ReportsIndexView.as_view(), name="index"),
    path("sales/", SalesReportView.as_view(), name="sales"),
    path("vouchers/", VoucherReportView.as_view(), name="vouchers"),
    path("expenses/", ExpenseReportView.as_view(), name="expenses"),
    path("inventory/", InventoryReportView.as_view(), name="inventory"),
    path("inventory/<int:item_id>/movement/", ItemMovementReportView.as_view(), name="item-movement"),
    path("profit/", ProfitReportView.as_view(), name="profit"),
    path("financial-center/", FinancialCenterView.as_view(), name="financial-center"),
    path("suppliers/<int:pk>/statement/", SupplierStatementView.as_view(), name="supplier-statement"),
    path("customers/<int:pk>/statement/", CustomerStatementView.as_view(), name="customer-statement"),
    path("owners/<int:pk>/statement/", OwnerStatementView.as_view(), name="owner-statement"),
]
