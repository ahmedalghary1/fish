from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from accounts.models import User
from core.choices import BakshaMovementTypeChoices, PartyTypeChoices, QuantityUnitChoices, VoucherTypeChoices
from core.models import TimeStampedModel
from core.utils import to_waqqa_quantity
from customers.models import Customer
from expenses.models import ExpenseType
from inventory.models import Item
from owners.models import Owner
from suppliers.models import Supplier


class Voucher(TimeStampedModel):
    voucher_number = models.CharField("رقم السند", max_length=30, unique=True, blank=True)
    voucher_type = models.CharField("نوع السند", max_length=20, choices=VoucherTypeChoices.choices)
    party_type = models.CharField("نوع الطرف", max_length=20, choices=PartyTypeChoices.choices)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="vouchers",
        verbose_name="المورد",
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="vouchers",
        verbose_name="العميل",
    )
    owner = models.ForeignKey(
        Owner,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="vouchers",
        verbose_name="المالك",
    )
    expense_type = models.ForeignKey(
        ExpenseType,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="vouchers",
        verbose_name="نوع المصروف",
    )
    date = models.DateField("التاريخ")
    amount = models.DecimalField(
        "المبلغ",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    notes = models.TextField("ملاحظات", blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="created_vouchers",
        verbose_name="أنشئ بواسطة",
    )

    class Meta:
        ordering = ("-date", "-id")
        verbose_name = "سند مالي"
        verbose_name_plural = "السندات المالية"

    def __str__(self):
        return self.voucher_number or f"سند {self.pk}"

    def get_absolute_url(self):
        return reverse("vouchers:detail", args=[self.pk])

    @property
    def party_name(self):
        if self.party_type == PartyTypeChoices.SUPPLIER and self.supplier:
            return self.supplier.name
        if self.party_type == PartyTypeChoices.CUSTOMER and self.customer:
            return self.customer.name
        if self.party_type == PartyTypeChoices.OWNER and self.owner:
            return self.owner.name
        if self.party_type == PartyTypeChoices.EXPENSE and self.expense_type:
            return self.expense_type.name
        return "-"

    @property
    def party_phone(self):
        if self.party_type == PartyTypeChoices.SUPPLIER and self.supplier:
            return self.supplier.phone
        if self.party_type == PartyTypeChoices.CUSTOMER and self.customer:
            return self.customer.phone
        if self.party_type == PartyTypeChoices.OWNER and self.owner:
            return self.owner.phone
        return ""

    @property
    def party_identifier(self):
        if self.party_type == PartyTypeChoices.SUPPLIER and self.supplier:
            return self.supplier_id
        if self.party_type == PartyTypeChoices.CUSTOMER and self.customer:
            return self.customer_id
        if self.party_type == PartyTypeChoices.OWNER and self.owner:
            return self.owner_id
        if self.party_type == PartyTypeChoices.EXPENSE and self.expense_type:
            return self.expense_type_id
        return None

    def clean(self):
        selected = {
            "supplier": self.supplier,
            "customer": self.customer,
            "owner": self.owner,
            "expense_type": self.expense_type,
        }
        filled_fields = [name for name, value in selected.items() if value]
        if len(filled_fields) != 1:
            raise ValidationError("يجب اختيار طرف واحد فقط في السند.")

        expected_map = {
            PartyTypeChoices.SUPPLIER: "supplier",
            PartyTypeChoices.CUSTOMER: "customer",
            PartyTypeChoices.OWNER: "owner",
            PartyTypeChoices.EXPENSE: "expense_type",
        }
        expected_field = expected_map.get(self.party_type)
        if filled_fields[0] != expected_field:
            raise ValidationError("نوع الطرف المختار لا يتوافق مع الحقل المعبأ.")

        if self.party_type == PartyTypeChoices.EXPENSE and self.voucher_type != VoucherTypeChoices.PAYMENT:
            raise ValidationError("المصروفات تقبل سندات الصرف فقط.")


class BakshaVoucher(TimeStampedModel):
    voucher_number = models.CharField("رقم سند البكش", max_length=30, unique=True, blank=True)
    movement_type = models.CharField("نوع حركة البكش", max_length=20, choices=BakshaMovementTypeChoices.choices)
    party_type = models.CharField("نوع الطرف", max_length=20, choices=PartyTypeChoices.choices)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="baksha_vouchers",
        verbose_name="المورد",
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="baksha_vouchers",
        verbose_name="العميل",
    )
    owner = models.ForeignKey(
        Owner,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="baksha_vouchers",
        verbose_name="المالك",
    )
    item = models.ForeignKey(Item, on_delete=models.PROTECT, related_name="baksha_vouchers", verbose_name="الصنف")
    date = models.DateField("التاريخ")
    baksha_count = models.DecimalField(
        "عدد البكش",
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    notes = models.TextField("ملاحظات", blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="created_baksha_vouchers",
        verbose_name="أنشئ بواسطة",
    )

    class Meta:
        ordering = ("-date", "-id")
        verbose_name = "سند بكش"
        verbose_name_plural = "سندات البكش"

    def __str__(self):
        return self.voucher_number or f"سند بكش {self.pk}"

    def get_absolute_url(self):
        return reverse("vouchers:baksha-detail", args=[self.pk])

    @property
    def waqqa_quantity(self):
        return to_waqqa_quantity(self.baksha_count, QuantityUnitChoices.BAKSHA)

    @property
    def party_name(self):
        if self.party_type == PartyTypeChoices.SUPPLIER and self.supplier:
            return self.supplier.name
        if self.party_type == PartyTypeChoices.CUSTOMER and self.customer:
            return self.customer.name
        if self.party_type == PartyTypeChoices.OWNER and self.owner:
            return self.owner.name
        return "-"

    @property
    def party_phone(self):
        if self.party_type == PartyTypeChoices.SUPPLIER and self.supplier:
            return self.supplier.phone
        if self.party_type == PartyTypeChoices.CUSTOMER and self.customer:
            return self.customer.phone
        if self.party_type == PartyTypeChoices.OWNER and self.owner:
            return self.owner.phone
        return ""

    @property
    def party_identifier(self):
        if self.party_type == PartyTypeChoices.SUPPLIER and self.supplier:
            return self.supplier_id
        if self.party_type == PartyTypeChoices.CUSTOMER and self.customer:
            return self.customer_id
        if self.party_type == PartyTypeChoices.OWNER and self.owner:
            return self.owner_id
        return None

    def clean(self):
        if self.party_type == PartyTypeChoices.EXPENSE:
            raise ValidationError("سندات البكش لا ترتبط بالمصروفات.")

        selected = {
            "supplier": self.supplier,
            "customer": self.customer,
            "owner": self.owner,
        }
        filled_fields = [name for name, value in selected.items() if value]
        if len(filled_fields) != 1:
            raise ValidationError("يجب اختيار طرف واحد فقط في سند البكش.")

        expected_map = {
            PartyTypeChoices.SUPPLIER: "supplier",
            PartyTypeChoices.CUSTOMER: "customer",
            PartyTypeChoices.OWNER: "owner",
        }
        expected_field = expected_map.get(self.party_type)
        if filled_fields[0] != expected_field:
            raise ValidationError("نوع الطرف المختار لا يتوافق مع الحقل المعبأ.")
