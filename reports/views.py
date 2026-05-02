from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.generic import ListView, TemplateView

from core.choices import PartyTypeChoices
from core.utils import decimal_or_zero
from customers.models import Customer
from expenses.models import ExpenseType
from inventory.models import Item, StockMovement
from invoices.models import SalesInvoice, SalesInvoiceItem
from owners.models import Owner
from suppliers.models import Supplier
from vouchers.models import Voucher


def _statement_opening_effect(party_type, opening_balance):
    if party_type == PartyTypeChoices.CUSTOMER:
        return opening_balance * Decimal("-1")
    return opening_balance


def _voucher_effect(voucher):
    if voucher.party_type == PartyTypeChoices.CUSTOMER:
        return voucher.amount if voucher.voucher_type == "receipt" else voucher.amount * Decimal("-1")
    if voucher.party_type == PartyTypeChoices.SUPPLIER:
        return voucher.amount if voucher.voucher_type == "payment" else voucher.amount * Decimal("-1")
    if voucher.party_type == PartyTypeChoices.OWNER:
        return voucher.amount if voucher.voucher_type == "receipt" else voucher.amount * Decimal("-1")
    return Decimal("0.00")


def build_party_statement(party, party_type, date_from=None, date_to=None):
    opening_effect = _statement_opening_effect(party_type, party.opening_balance)
    events = [
        {
            "date": None,
            "reference": "افتتاحي",
            "description": "الرصيد الافتتاحي",
            "effect": opening_effect,
        }
    ]

    voucher_filters = {"party_type": party_type}
    if party_type == PartyTypeChoices.SUPPLIER:
        voucher_filters["supplier"] = party
    elif party_type == PartyTypeChoices.CUSTOMER:
        voucher_filters["customer"] = party
    elif party_type == PartyTypeChoices.OWNER:
        voucher_filters["owner"] = party

    vouchers = Voucher.objects.filter(**voucher_filters).order_by("date", "id")
    if date_from:
        vouchers = vouchers.filter(date__gte=date_from)
    if date_to:
        vouchers = vouchers.filter(date__lte=date_to)

    for voucher in vouchers:
        events.append(
            {
                "date": voucher.date,
                "reference": voucher.voucher_number,
                "description": f"{voucher.get_voucher_type_display()} {voucher.get_party_type_display()}",
                "effect": _voucher_effect(voucher),
            }
        )

    if party_type == PartyTypeChoices.CUSTOMER:
        invoices = party.sales_invoices.order_by("date", "id")
        if date_from:
            invoices = invoices.filter(date__gte=date_from)
        if date_to:
            invoices = invoices.filter(date__lte=date_to)
        for invoice in invoices:
            events.append(
                {
                    "date": invoice.date,
                    "reference": invoice.invoice_number,
                    "description": "فاتورة بيع",
                    "effect": invoice.remaining * Decimal("-1"),
                }
            )

    events.sort(key=lambda row: (row["date"] is not None, row["date"] or "", row["reference"]))

    running_balance = Decimal("0.00")
    rows = []
    for event in events:
        running_balance += event["effect"]
        rows.append(
            {
                **event,
                "for_party": event["effect"] if event["effect"] > 0 else Decimal("0.00"),
                "against_party": abs(event["effect"]) if event["effect"] < 0 else Decimal("0.00"),
                "balance_value": abs(running_balance),
                "balance_label": "له" if running_balance > 0 else "عليه" if running_balance < 0 else "متوازن",
            }
        )

    return {
        "rows": rows,
        "final_balance": abs(running_balance),
        "final_balance_label": "له" if running_balance > 0 else "عليه" if running_balance < 0 else "متوازن",
    }


class ReportsIndexView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    permission_required = "invoices.view_salesinvoice"
    template_name = "reports/index.html"


class SalesReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "invoices.view_salesinvoice"
    model = SalesInvoice
    template_name = "reports/sales_report.html"
    context_object_name = "invoices"
    paginate_by = 20

    def get_queryset(self):
        queryset = SalesInvoice.objects.select_related("customer").prefetch_related("items")
        customer_id = self.request.GET.get("customer")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset.order_by("-date", "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["customers"] = Customer.objects.order_by("name")
        context["total_sales"] = decimal_or_zero(self.get_queryset().aggregate(total=Sum("net_total"))["total"])
        return context


class VoucherReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "vouchers.view_voucher"
    model = Voucher
    template_name = "reports/voucher_report.html"
    context_object_name = "vouchers"
    paginate_by = 20

    def get_queryset(self):
        queryset = Voucher.objects.select_related("supplier", "customer", "owner", "expense_type")
        voucher_type = self.request.GET.get("voucher_type")
        party_type = self.request.GET.get("party_type")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if voucher_type:
            queryset = queryset.filter(voucher_type=voucher_type)
        if party_type:
            queryset = queryset.filter(party_type=party_type)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset.order_by("-date", "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_amount"] = decimal_or_zero(self.get_queryset().aggregate(total=Sum("amount"))["total"])
        return context


class ExpenseReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "vouchers.view_voucher"
    model = Voucher
    template_name = "reports/expense_report.html"
    context_object_name = "vouchers"
    paginate_by = 20

    def get_queryset(self):
        queryset = Voucher.objects.select_related("expense_type").filter(party_type="expense", voucher_type="payment")
        expense_type = self.request.GET.get("expense_type")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if expense_type:
            queryset = queryset.filter(expense_type_id=expense_type)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        return queryset.order_by("-date", "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["expense_types"] = ExpenseType.objects.order_by("name").values_list("id", "name")
        context["total_amount"] = decimal_or_zero(self.get_queryset().aggregate(total=Sum("amount"))["total"])
        return context


class InventoryReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "inventory.view_item"
    model = Item
    template_name = "reports/inventory_report.html"
    context_object_name = "items"
    paginate_by = 20

    def get_queryset(self):
        queryset = Item.objects.all().order_by("name")
        stock = self.request.GET.get("stock")
        if stock == "empty":
            queryset = queryset.filter(current_qty__lte=0)
        return queryset


class ItemMovementReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "inventory.view_stockmovement"
    model = StockMovement
    template_name = "reports/item_movement_report.html"
    context_object_name = "movements"
    paginate_by = 20

    def get_item(self):
        item_id = self.kwargs["item_id"]
        return get_object_or_404(Item, pk=item_id)

    def get_queryset(self):
        queryset = StockMovement.objects.filter(item=self.get_item()).select_related("item")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        if date_from:
            queryset = queryset.filter(movement_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(movement_date__lte=date_to)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["item"] = self.get_item()
        return context


class ProfitReportView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    permission_required = "invoices.view_salesinvoice"
    template_name = "reports/profit_report.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        invoice_items = SalesInvoiceItem.objects.select_related("item")
        sales_total = decimal_or_zero(invoice_items.aggregate(total=Sum("line_total"))["total"])
        estimated_cost = Decimal("0.00")
        context["sales_total"] = sales_total
        context["estimated_cost"] = estimated_cost
        context["estimated_profit"] = sales_total - estimated_cost
        return context


class FinancialCenterView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    permission_required = "invoices.view_salesinvoice"
    template_name = "reports/financial_center.html"

    def get_selected_date(self):
        requested_date = self.request.GET.get("date")
        if requested_date:
            return parse_date(requested_date) or timezone.localdate()
        return timezone.localdate()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_date = self.get_selected_date()

        incoming_movements = StockMovement.objects.select_related("item").filter(
            movement_date=selected_date,
            quantity_in__gt=0,
        )
        invoices = SalesInvoice.objects.select_related("customer").prefetch_related("items__item").filter(date=selected_date)
        sold_lines = SalesInvoiceItem.objects.select_related("invoice", "item").filter(invoice__date=selected_date)
        expense_vouchers = Voucher.objects.select_related("expense_type").filter(
            date=selected_date,
            party_type="expense",
            voucher_type="payment",
        )

        incoming_rows = [
            {
                "item": movement.item,
                "quantity": movement.quantity_in,
                "unit": "وئة",
                "baksha_count": movement.quantity_in / Decimal("20"),
                "price": movement.unit_price,
                "total": movement.total_value,
                "reference": movement.reference,
            }
            for movement in incoming_movements
        ]
        sold_rows = [
            {
                "item": line.item,
                "quantity": line.qty,
                "unit": line.get_sale_unit_display(),
                "baksha_count": line.baksha_count,
                "price": line.price,
                "total": line.line_total,
                "commission_per_unit": line.commission_per_unit,
                "commission_total": line.commission_total,
                "invoice": line.invoice,
            }
            for line in sold_lines
        ]

        total_sales = decimal_or_zero(invoices.aggregate(total=Sum("net_total"))["total"])
        total_incoming = decimal_or_zero(incoming_movements.aggregate(total=Sum("total_value"))["total"])
        total_expenses = decimal_or_zero(expense_vouchers.aggregate(total=Sum("amount"))["total"])
        total_commission = decimal_or_zero(invoices.aggregate(total=Sum("total_commission"))["total"])
        net_profit = total_sales - total_incoming - total_expenses - total_commission

        context.update(
            {
                "selected_date": selected_date,
                "incoming_rows": incoming_rows,
                "sold_rows": sold_rows,
                "expense_vouchers": expense_vouchers,
                "total_sales": total_sales,
                "total_incoming": total_incoming,
                "total_expenses": total_expenses,
                "total_commission": total_commission,
                "net_profit": net_profit,
                "cost_is_available": any(row["total"] for row in incoming_rows),
            }
        )
        return context


class BaseStatementView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    permission_required = "vouchers.view_voucher"
    template_name = "reports/statement.html"
    model = None
    party_type = None
    context_name = "party"

    def get_party(self):
        return get_object_or_404(self.model, pk=self.kwargs["pk"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")
        party = self.get_party()
        statement = build_party_statement(party, self.party_type, date_from, date_to)
        context[self.context_name] = party
        context["party"] = party
        context["statement"] = statement
        context["date_from"] = date_from
        context["date_to"] = date_to
        return context


class SupplierStatementView(BaseStatementView):
    model = Supplier
    party_type = PartyTypeChoices.SUPPLIER
    context_name = "supplier"


class CustomerStatementView(BaseStatementView):
    model = Customer
    party_type = PartyTypeChoices.CUSTOMER
    context_name = "customer"


class OwnerStatementView(BaseStatementView):
    model = Owner
    party_type = PartyTypeChoices.OWNER
    context_name = "owner"
