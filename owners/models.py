from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from core.models import TimeStampedModel


class Owner(TimeStampedModel):
    name = models.CharField("اسم المالك", max_length=255, unique=True)
    phone = models.CharField("رقم الهاتف", max_length=30, blank=True)
    address = models.TextField("العنوان", blank=True)
    opening_balance = models.DecimalField(
        "الرصيد الافتتاحي",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "مالك"
        verbose_name_plural = "الملاك"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("owners:detail", args=[self.pk])
