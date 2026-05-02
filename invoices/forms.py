from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.forms import inlineformset_factory

from customers.models import Customer
from inventory.models import Item
from core.choices import SaleTypeChoices
from core.utils import to_waqqa_quantity

from .models import SalesInvoice, SalesInvoiceItem


class SalesInvoiceForm(forms.ModelForm):
    customer_lookup_id = forms.IntegerField(label="رقم العميل", required=False, min_value=1)

    class Meta:
        model = SalesInvoice
        fields = ("date", "customer", "sale_type", "discount", "cash_paid", "notes")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
        labels = {
            "date": "التاريخ",
            "customer": "العميل",
            "sale_type": "نوع البيع",
            "discount": "خصم الفاتورة",
            "cash_paid": "المدفوع نقدًا",
            "notes": "ملاحظات",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["customer"].queryset = Customer.objects.all()
        self.fields["sale_type"].initial = SaleTypeChoices.RETAIL
        if self.instance and self.instance.pk:
            self.fields["customer_lookup_id"].initial = self.instance.customer_id

    def clean(self):
        cleaned_data = super().clean()
        customer_lookup_id = cleaned_data.get("customer_lookup_id")
        if customer_lookup_id:
            try:
                cleaned_data["customer"] = Customer.objects.get(pk=customer_lookup_id)
            except Customer.DoesNotExist:
                self.add_error("customer_lookup_id", "لا يوجد عميل بهذا الرقم.")
        elif not cleaned_data.get("customer"):
            self.add_error("customer", "اختر العميل أو أدخل رقم العميل.")

        discount = cleaned_data.get("discount") or Decimal("0.00")
        cash_paid = cleaned_data.get("cash_paid") or Decimal("0.00")
        if discount < 0 or cash_paid < 0:
            raise ValidationError("لا يمكن إدخال قيم سالبة في الفاتورة.")
        return cleaned_data


class SalesInvoiceItemForm(forms.ModelForm):
    class Meta:
        model = SalesInvoiceItem
        fields = ("item", "sale_unit", "qty", "price", "discount", "commission_per_unit")
        labels = {
            "item": "الصنف",
            "sale_unit": "وحدة البيع",
            "qty": "الكمية",
            "price": "السعر اليدوي",
            "discount": "خصم السطر",
            "commission_per_unit": "عمولة الوحدة",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["item"].queryset = Item.objects.all()

    def clean(self):
        cleaned_data = super().clean()
        qty = cleaned_data.get("qty") or Decimal("0.000")
        sale_unit = cleaned_data.get("sale_unit")
        price = cleaned_data.get("price") or Decimal("0.00")
        discount = cleaned_data.get("discount") or Decimal("0.00")
        commission_per_unit = cleaned_data.get("commission_per_unit") or Decimal("0.00")
        if qty <= 0:
            raise ValidationError("الكمية يجب أن تكون أكبر من صفر.")
        if price < 0 or commission_per_unit < 0:
            raise ValidationError("لا يمكن إدخال السعر أو العمولة بقيمة سالبة.")
        if discount > (qty * price):
            raise ValidationError("خصم السطر أكبر من إجمالي السطر.")
        if sale_unit:
            cleaned_data["stock_qty"] = to_waqqa_quantity(qty, sale_unit)
            cleaned_data["commission_total"] = qty * commission_per_unit
        return cleaned_data


SalesInvoiceItemFormSet = inlineformset_factory(
    SalesInvoice,
    SalesInvoiceItem,
    form=SalesInvoiceItemForm,
    extra=1,
    can_delete=True,
)
