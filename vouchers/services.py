from django.db import transaction
from django.core.exceptions import ValidationError

from accounting.services import replace_journal_entries_for_voucher
from core.choices import BakshaMovementTypeChoices, StockMovementTypeChoices, VoucherTypeChoices
from core.utils import next_document_number
from inventory.models import StockMovement
from inventory.services import recalculate_item_quantity
from .models import BakshaVoucher


@transaction.atomic
def save_voucher(voucher, user):
    if not voucher.pk and not voucher.voucher_number:
        prefix = "RC-" if voucher.voucher_type == VoucherTypeChoices.RECEIPT else "PV-"
        voucher.voucher_number = next_document_number(type(voucher), "voucher_number", prefix)

    if not voucher.created_by_id:
        voucher.created_by = user

    voucher.full_clean()
    voucher.save()
    replace_journal_entries_for_voucher(voucher)
    return voucher


def _apply_baksha_effect(voucher, reverse=False):
    item = voucher.item
    quantity = voucher.waqqa_quantity
    is_in = voucher.movement_type == BakshaMovementTypeChoices.IN

    if reverse:
        item.current_qty = item.current_qty - quantity if is_in else item.current_qty + quantity
    else:
        if not is_in and item.current_qty < quantity:
            raise ValidationError(f"عدد البكش الخارج أكبر من المتاح للصنف {item.name}.")
        item.current_qty = item.current_qty + quantity if is_in else item.current_qty - quantity

    item.save(update_fields=["current_qty", "updated_at"])
    return item.current_qty


@transaction.atomic
def save_baksha_voucher(voucher, user):
    if voucher.pk:
        old_voucher = BakshaVoucher.objects.select_related("item").get(pk=voucher.pk)
        _apply_baksha_effect(old_voucher, reverse=True)
        StockMovement.objects.filter(reference=old_voucher.voucher_number).delete()

    if not voucher.pk and not voucher.voucher_number:
        prefix = "BK-IN-" if voucher.movement_type == BakshaMovementTypeChoices.IN else "BK-OUT-"
        voucher.voucher_number = next_document_number(type(voucher), "voucher_number", prefix)

    if not voucher.created_by_id:
        voucher.created_by = user

    voucher.full_clean()
    balance_after = _apply_baksha_effect(voucher)
    voucher.save()
    StockMovement.objects.create(
        item=voucher.item,
        movement_type=StockMovementTypeChoices.ADJUSTMENT,
        movement_date=voucher.date,
        reference=voucher.voucher_number,
        quantity_in=voucher.waqqa_quantity if voucher.movement_type == BakshaMovementTypeChoices.IN else 0,
        quantity_out=voucher.waqqa_quantity if voucher.movement_type == BakshaMovementTypeChoices.OUT else 0,
        balance_after=balance_after,
        notes=f"{voucher.get_movement_type_display()} - {voucher.party_name} - {voucher.baksha_count} بكشة",
    )
    recalculate_item_quantity(voucher.item)
    return voucher


@transaction.atomic
def delete_baksha_voucher(voucher):
    _apply_baksha_effect(voucher, reverse=True)
    StockMovement.objects.filter(reference=voucher.voucher_number).delete()
    item = voucher.item
    voucher.delete()
    recalculate_item_quantity(item)
