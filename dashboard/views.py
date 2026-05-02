from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.views.generic import TemplateView

from core.utils import decimal_or_zero
from customers.models import Customer
from expenses.models import ExpenseType
from inventory.models import Item
from invoices.models import SalesInvoice
from suppliers.models import Supplier
from vouchers.models import Voucher


class DashboardHomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["supplier_count"] = Supplier.objects.count()
        context["customer_count"] = Customer.objects.count()
        context["item_count"] = Item.objects.count()
        context["invoice_count"] = SalesInvoice.objects.count()
        context["total_sales"] = decimal_or_zero(SalesInvoice.objects.aggregate(total=Sum("net_total"))["total"])
        context["total_receipts"] = decimal_or_zero(
            Voucher.objects.filter(voucher_type="receipt").aggregate(total=Sum("amount"))["total"]
        )
        context["total_expenses"] = decimal_or_zero(
            Voucher.objects.filter(party_type="expense", voucher_type="payment").aggregate(total=Sum("amount"))["total"]
        )
        context["low_stock_items"] = Item.objects.filter(current_qty__lte=0).order_by("current_qty")[:8]
        context["recent_invoices"] = SalesInvoice.objects.select_related("customer").order_by("-created_at")[:5]
        context["recent_vouchers"] = Voucher.objects.select_related("supplier", "customer", "owner", "expense_type").order_by("-created_at")[:5]
        context["expense_types_count"] = ExpenseType.objects.count()
        return context
