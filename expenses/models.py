from django.db import models
from django.urls import reverse

from core.choices import StatusChoices
from core.models import TimeStampedModel


class ExpenseType(TimeStampedModel):
    name = models.CharField("اسم نوع المصروف", max_length=255, unique=True)
    status = models.CharField("الحالة", max_length=20, choices=StatusChoices.choices, default=StatusChoices.ACTIVE)

    class Meta:
        ordering = ("name",)
        verbose_name = "نوع مصروف"
        verbose_name_plural = "أنواع المصروفات"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("expenses:list")
