from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from core.choices import JournalEntryTypeChoices


class JournalEntry(models.Model):
    entry_number = models.CharField("رقم القيد", max_length=30, unique=True)
    date = models.DateField("التاريخ")
    entry_type = models.CharField("نوع القيد", max_length=30, choices=JournalEntryTypeChoices.choices)
    reference_no = models.CharField("رقم المرجع", max_length=50, blank=True)
    description = models.TextField("الوصف")
    debit_account = models.CharField("الحساب المدين", max_length=255)
    credit_account = models.CharField("الحساب الدائن", max_length=255)
    debit = models.DecimalField(
        "مدين",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    credit = models.DecimalField(
        "دائن",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    related_voucher = models.ForeignKey(
        "vouchers.Voucher",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="journal_entries",
        verbose_name="السند المرتبط",
    )
    related_invoice = models.ForeignKey(
        "invoices.SalesInvoice",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="journal_entries",
        verbose_name="الفاتورة المرتبطة",
    )
    created_at = models.DateTimeField("تاريخ الإنشاء", auto_now_add=True)

    class Meta:
        ordering = ("-date", "-id")
        verbose_name = "قيد يومية"
        verbose_name_plural = "قيود اليومية"

    def __str__(self):
        return self.entry_number
