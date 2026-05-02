from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from accounting.services import replace_journal_entries_for_invoice
from core.choices import StockMovementTypeChoices
from core.utils import next_document_number, to_waqqa_quantity
from inventory.models import StockMovement
from inventory.services import recalculate_item_quantity

from .models import SalesInvoiceItem


@transaction.atomic
def save_invoice(invoice, form, formset, user):
    existing_items = list(invoice.items.select_related("item")) if invoice.pk else []
    if invoice.pk:
        for old_item in existing_items:
            old_item.item.current_qty += old_item.stock_qty or to_waqqa_quantity(old_item.qty, old_item.sale_unit)
            old_item.item.save(update_fields=["current_qty", "updated_at"])
        invoice.items.all().delete()
        StockMovement.objects.filter(reference=invoice.invoice_number, movement_type=StockMovementTypeChoices.SALE).delete()

    line_payloads = []
    subtotal = Decimal("0.00")
    total_commission = Decimal("0.00")
    for line_form in formset.forms:
        if not hasattr(line_form, "cleaned_data"):
            continue
        data = line_form.cleaned_data
        if not data or data.get("DELETE"):
            continue

        item = data["item"]
        qty = data["qty"]
        sale_unit = data["sale_unit"]
        stock_qty = data.get("stock_qty") or to_waqqa_quantity(qty, sale_unit)
        price = data["price"]
        discount = data.get("discount") or Decimal("0.00")
        commission_per_unit = data.get("commission_per_unit") or Decimal("0.00")
        commission_total = data.get("commission_total") or (qty * commission_per_unit)
        line_total = (qty * price) - discount
        if item.current_qty < stock_qty:
            raise ValidationError(
                f"الكمية المطلوبة من الصنف {item.name} أكبر من المتاح بالمخزون. "
                f"المتاح {item.display_quantity_with_unit}."
            )

        subtotal += line_total
        total_commission += commission_total
        line_payloads.append(
            {
                "item": item,
                "qty": qty,
                "sale_unit": sale_unit,
                "stock_qty": stock_qty,
                "price": price,
                "discount": discount,
                "line_total": line_total,
                "commission_per_unit": commission_per_unit,
                "commission_total": commission_total,
            }
        )

    if not line_payloads:
        raise ValidationError("يجب أن تحتوي الفاتورة على صنف واحد على الأقل.")

    invoice.subtotal = subtotal
    invoice.total_commission = total_commission
    invoice.discount = form.cleaned_data.get("discount") or Decimal("0.00")
    invoice.net_total = subtotal - invoice.discount
    invoice.cash_paid = form.cleaned_data.get("cash_paid") or Decimal("0.00")
    if invoice.cash_paid > invoice.net_total:
        raise ValidationError("المدفوع نقدًا لا يمكن أن يتجاوز صافي الفاتورة.")
    invoice.remaining = invoice.net_total - invoice.cash_paid

    if not invoice.pk and not invoice.invoice_number:
        invoice.invoice_number = next_document_number(type(invoice), "invoice_number", "INV-")
    if not invoice.created_by_id:
        invoice.created_by = user

    invoice.full_clean()
    invoice.save()

    for payload in line_payloads:
        item = payload["item"]
        SalesInvoiceItem.objects.create(invoice=invoice, **payload)
        item.current_qty -= payload["stock_qty"]
        item.save(update_fields=["current_qty", "updated_at"])
        StockMovement.objects.create(
            item=item,
            movement_type=StockMovementTypeChoices.SALE,
            movement_date=invoice.date,
            reference=invoice.invoice_number,
            quantity_out=payload["stock_qty"],
            balance_after=item.current_qty,
            notes=f"فاتورة بيع للعميل {invoice.customer.name}",
        )
        recalculate_item_quantity(item)

    replace_journal_entries_for_invoice(invoice)
    return invoice


@transaction.atomic
def delete_invoice(invoice):
    affected_items = []
    for line in invoice.items.select_related("item"):
        line.item.current_qty += line.stock_qty or to_waqqa_quantity(line.qty, line.sale_unit)
        line.item.save(update_fields=["current_qty", "updated_at"])
        affected_items.append(line.item)
    StockMovement.objects.filter(reference=invoice.invoice_number, movement_type=StockMovementTypeChoices.SALE).delete()
    for item in affected_items:
        recalculate_item_quantity(item)
    invoice.delete()
