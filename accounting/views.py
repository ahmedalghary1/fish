from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic import DetailView, TemplateView

from core.choices import StockMovementTypeChoices
from inventory.models import StockMovement
from invoices.models import SalesInvoice
from vouchers.models import BakshaVoucher, Voucher

from .models import JournalEntry


class JournalEntryListView(PermissionRequiredMixin, TemplateView):
    permission_required = "accounting.view_journalentry"
    template_name = "accounting/list.html"

    def _matches_search(self, row, query):
        if not query:
            return True
        haystack = " ".join(str(row.get(key, "")) for key in ("reference", "type", "party", "description", "notes"))
        return query in haystack.lower()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip().lower()
        transaction_type = self.request.GET.get("transaction_type")
        date_from = self.request.GET.get("date_from")
        date_to = self.request.GET.get("date_to")

        invoices = SalesInvoice.objects.select_related("customer").prefetch_related("items")
        baksha_vouchers = BakshaVoucher.objects.select_related("supplier", "customer", "owner", "item")
        vouchers = Voucher.objects.select_related("supplier", "customer", "owner", "expense_type")
        movements = (
            StockMovement.objects.select_related("item")
            .exclude(movement_type=StockMovementTypeChoices.SALE)
            .exclude(reference__startswith="BK-")
        )

        if date_from:
            invoices = invoices.filter(date__gte=date_from)
            baksha_vouchers = baksha_vouchers.filter(date__gte=date_from)
            vouchers = vouchers.filter(date__gte=date_from)
            movements = movements.filter(movement_date__gte=date_from)
        if date_to:
            invoices = invoices.filter(date__lte=date_to)
            baksha_vouchers = baksha_vouchers.filter(date__lte=date_to)
            vouchers = vouchers.filter(date__lte=date_to)
            movements = movements.filter(movement_date__lte=date_to)

        rows = []
        for invoice in invoices:
            quantity = sum((line.stock_qty for line in invoice.items.all()), start=0)
            rows.append(
                {
                    "timestamp": invoice.created_at,
                    "date": invoice.date,
                    "type": "فاتورة بيع",
                    "type_key": "invoice",
                    "reference": invoice.invoice_number,
                    "party": f"#{invoice.customer_id} - {invoice.customer.name}",
                    "description": f"بيع للعميل {invoice.customer.name}",
                    "quantity": quantity,
                    "unit": "وئة",
                    "amount": invoice.net_total,
                    "commission": invoice.total_commission,
                    "notes": invoice.notes,
                }
            )

        for voucher in vouchers:
            rows.append(
                {
                    "timestamp": voucher.created_at,
                    "date": voucher.date,
                    "type": "مصروف" if voucher.party_type == "expense" else f"سند {voucher.get_voucher_type_display()}",
                    "type_key": "expense" if voucher.party_type == "expense" else "voucher",
                    "reference": voucher.voucher_number,
                    "party": f"#{voucher.party_identifier} - {voucher.party_name}" if voucher.party_identifier else voucher.party_name,
                    "description": f"{voucher.get_voucher_type_display()} - {voucher.get_party_type_display()}",
                    "quantity": "",
                    "unit": "",
                    "amount": voucher.amount,
                    "commission": "",
                    "notes": voucher.notes,
                }
            )

        for voucher in baksha_vouchers:
            rows.append(
                {
                    "timestamp": voucher.created_at,
                    "date": voucher.date,
                    "type": "سند بكش",
                    "type_key": "baksha",
                    "reference": voucher.voucher_number,
                    "party": f"#{voucher.party_identifier} - {voucher.party_name}" if voucher.party_identifier else voucher.party_name,
                    "description": f"{voucher.get_movement_type_display()} - {voucher.item.name}",
                    "quantity": voucher.baksha_count,
                    "unit": "بكشة",
                    "amount": "",
                    "commission": "",
                    "notes": voucher.notes,
                }
            )

        for movement in movements:
            quantity = movement.quantity_in or movement.quantity_out
            direction = "وارد" if movement.quantity_in else "صادر"
            rows.append(
                {
                    "timestamp": movement.created_at,
                    "date": movement.movement_date,
                    "type": "حركة مخزون",
                    "type_key": "stock",
                    "reference": movement.reference,
                    "party": movement.item.name,
                    "description": f"{direction} مخزون - {movement.get_movement_type_display()}",
                    "quantity": quantity,
                    "unit": "وئة",
                    "amount": movement.total_value if movement.total_value else "",
                    "commission": "",
                    "notes": movement.notes,
                }
            )

        if transaction_type:
            rows = [row for row in rows if row["type_key"] == transaction_type]
        rows = [row for row in rows if self._matches_search(row, query)]
        rows.sort(key=lambda row: (row["date"], row["timestamp"]), reverse=True)

        context["entries"] = rows
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context


class JournalEntryDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "accounting.view_journalentry"
    model = JournalEntry
    template_name = "accounting/detail.html"
    context_object_name = "entry"
