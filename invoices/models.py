from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from accounts.models import User
from core.choices import SaleTypeChoices
from core.choices import QuantityUnitChoices
from core.models import TimeStampedModel
from core.utils import from_waqqa_quantity, to_waqqa_quantity
from customers.models import Customer
from inventory.models import Item


class SalesInvoice(TimeStampedModel):
    invoice_number = models.CharField("رقم الفاتورة", max_length=30, unique=True, blank=True)
    date = models.DateField("التاريخ")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="sales_invoices", verbose_name="العميل")
    sale_type = models.CharField(
        "نوع البيع",
        max_length=20,
        choices=SaleTypeChoices.choices,
        default=SaleTypeChoices.RETAIL,
    )
    subtotal = models.DecimalField("الإجمالي الفرعي", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_commission = models.DecimalField(
        "إجمالي العمولة",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    discount = models.DecimalField(
        "الخصم",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    net_total = models.DecimalField("الصافي", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    cash_paid = models.DecimalField(
        "المدفوع نقدًا",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    remaining = models.DecimalField("المتبقي", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField("ملاحظات", blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="sales_invoices",
        verbose_name="أنشئ بواسطة",
    )

    class Meta:
        ordering = ("-date", "-id")
        verbose_name = "فاتورة بيع"
        verbose_name_plural = "فواتير البيع"

    def __str__(self):
        return self.invoice_number or f"فاتورة {self.pk}"

    def get_absolute_url(self):
        return reverse("invoices:detail", args=[self.pk])

    @property
    def total_baksha_count(self):
        return sum((line.baksha_count for line in self.items.all()), Decimal("0.000"))


class SalesInvoiceItem(models.Model):
    invoice = models.ForeignKey(SalesInvoice, on_delete=models.CASCADE, related_name="items", verbose_name="الفاتورة")
    item = models.ForeignKey(Item, on_delete=models.PROTECT, related_name="invoice_items", verbose_name="الصنف")
    qty = models.DecimalField(
        "الكمية",
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    sale_unit = models.CharField(
        "وحدة البيع",
        max_length=20,
        choices=QuantityUnitChoices.choices,
        default=QuantityUnitChoices.WAQQA,
    )
    stock_qty = models.DecimalField(
        "الكمية بالوئة",
        max_digits=12,
        decimal_places=3,
        default=Decimal("0.000"),
        validators=[MinValueValidator(Decimal("0.000"))],
    )
    price = models.DecimalField(
        "السعر",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    discount = models.DecimalField(
        "خصم السطر",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    line_total = models.DecimalField("إجمالي السطر", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    commission_per_unit = models.DecimalField(
        "عمولة الوحدة",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    commission_total = models.DecimalField("إجمالي العمولة", max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        verbose_name = "عنصر فاتورة"
        verbose_name_plural = "عناصر فواتير البيع"

    def __str__(self):
        return f"{self.invoice.invoice_number} - {self.item.name}"

    @property
    def baksha_count(self):
        return from_waqqa_quantity(self.stock_qty, QuantityUnitChoices.BAKSHA)

    def save(self, *args, **kwargs):
        self.stock_qty = to_waqqa_quantity(self.qty, self.sale_unit)
        self.line_total = (self.qty * self.price) - self.discount
        self.commission_total = self.qty * self.commission_per_unit
        super().save(*args, **kwargs)
