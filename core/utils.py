from decimal import Decimal

from django.db.models import Max

from core.choices import QuantityUnitChoices

ZERO_DECIMAL = Decimal("0.00")
WAQQA_PER_BAKSHA = Decimal("20")


def next_document_number(model_class, field_name, prefix):
    latest_value = (
        model_class.objects.filter(**{f"{field_name}__startswith": prefix})
        .aggregate(max_value=Max(field_name))
        .get("max_value")
    )
    if not latest_value:
        return f"{prefix}0001"

    suffix = latest_value.replace(prefix, "")
    next_number = int(suffix) + 1 if suffix.isdigit() else 1
    return f"{prefix}{next_number:04d}"


def decimal_or_zero(value):
    if value is None:
        return ZERO_DECIMAL
    return Decimal(value)


def to_waqqa_quantity(quantity, unit):
    quantity = Decimal(quantity or "0")
    if unit == QuantityUnitChoices.BAKSHA:
        return quantity * WAQQA_PER_BAKSHA
    return quantity


def from_waqqa_quantity(quantity, unit):
    quantity = Decimal(quantity or "0")
    if unit == QuantityUnitChoices.BAKSHA:
        return quantity / WAQQA_PER_BAKSHA
    return quantity
