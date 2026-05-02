from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from core.choices import QuantityUnitChoices, StockMovementTypeChoices
from core.models import TimeStampedModel
from core.utils import from_waqqa_quantity


class Item(TimeStampedModel):
    name = models.CharField("اسم الصنف", max_length=255, unique=True)
    item_number = models.CharField("رقم الصنف", max_length=50, unique=True)
    current_qty = models.DecimalField(
        "الكمية بالوئة",
        max_digits=12,
        decimal_places=3,
        default=Decimal("0.000"),
        validators=[MinValueValidator(Decimal("0.000"))],
    )
    quantity_unit = models.CharField(
        "وحدة القياس",
        max_length=20,
        choices=QuantityUnitChoices.choices,
        default=QuantityUnitChoices.WAQQA,
    )

    class Meta:
        ordering = ("item_number", "name")
        verbose_name = "صنف"
        verbose_name_plural = "الأصناف"

    def __str__(self):
        return self.name

    def clean(self):
        if self.current_qty < 0:
            raise ValidationError("لا يمكن أن تكون الكمية سالبة.")

    def get_absolute_url(self):
        return reverse("inventory:detail", args=[self.pk])

    @property
    def display_quantity(self):
        return from_waqqa_quantity(self.current_qty, self.quantity_unit)

    @property
    def display_quantity_with_unit(self):
        return f"{self.display_quantity} {self.get_quantity_unit_display()}"


class StockMovement(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="movements", verbose_name="الصنف")
    movement_type = models.CharField(
        "نوع الحركة",
        max_length=20,
        choices=StockMovementTypeChoices.choices,
        default=StockMovementTypeChoices.ADJUSTMENT,
    )
    movement_date = models.DateField("التاريخ")
    reference = models.CharField("المرجع", max_length=120, blank=True)
    quantity_in = models.DecimalField(
        "وارد",
        max_digits=12,
        decimal_places=3,
        default=Decimal("0.000"),
        validators=[MinValueValidator(Decimal("0.000"))],
    )
    quantity_out = models.DecimalField(
        "صادر",
        max_digits=12,
        decimal_places=3,
        default=Decimal("0.000"),
        validators=[MinValueValidator(Decimal("0.000"))],
    )
    balance_after = models.DecimalField("الرصيد بعد الحركة", max_digits=12, decimal_places=3, default=Decimal("0.000"))
    unit_price = models.DecimalField(
        "سعر الوحدة",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    total_value = models.DecimalField(
        "إجمالي القيمة",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    notes = models.TextField("ملاحظات", blank=True)
    created_at = models.DateTimeField("تاريخ الإنشاء", auto_now_add=True)

    class Meta:
        ordering = ("-movement_date", "-id")
        verbose_name = "حركة مخزون"
        verbose_name_plural = "حركات المخزون"

    def __str__(self):
        return f"{self.item.name} - {self.get_movement_type_display()}"
