from django import forms
from django.core.exceptions import ValidationError

from core.choices import PartyTypeChoices
from customers.models import Customer
from expenses.models import ExpenseType
from inventory.models import Item
from owners.models import Owner
from suppliers.models import Supplier

from .models import BakshaVoucher, Voucher


class VoucherForm(forms.ModelForm):
    supplier_lookup_id = forms.IntegerField(label="رقم المورد", required=False, min_value=1)
    customer_lookup_id = forms.IntegerField(label="رقم العميل", required=False, min_value=1)
    owner_lookup_id = forms.IntegerField(label="رقم المالك", required=False, min_value=1)

    class Meta:
        model = Voucher
        fields = (
            "voucher_type",
            "party_type",
            "supplier",
            "customer",
            "owner",
            "expense_type",
            "date",
            "amount",
            "notes",
        )
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
        labels = {
            "voucher_type": "نوع السند",
            "party_type": "نوع الطرف",
            "supplier": "المورد",
            "customer": "العميل",
            "owner": "المالك",
            "expense_type": "نوع المصروف",
            "date": "التاريخ",
            "amount": "المبلغ",
            "notes": "ملاحظات",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["supplier"].queryset = Supplier.objects.all()
        self.fields["customer"].queryset = Customer.objects.all()
        self.fields["owner"].queryset = Owner.objects.all()
        self.fields["expense_type"].queryset = ExpenseType.objects.filter(status="active")
        if self.instance and self.instance.pk:
            self.fields["supplier_lookup_id"].initial = self.instance.supplier_id
            self.fields["customer_lookup_id"].initial = self.instance.customer_id
            self.fields["owner_lookup_id"].initial = self.instance.owner_id

    def clean(self):
        cleaned_data = super().clean()
        lookup_map = {
            "supplier": (Supplier, "supplier_lookup_id"),
            "customer": (Customer, "customer_lookup_id"),
            "owner": (Owner, "owner_lookup_id"),
        }
        for field_name, (model_class, lookup_field) in lookup_map.items():
            lookup_id = cleaned_data.get(lookup_field)
            if not lookup_id:
                continue
            try:
                cleaned_data[field_name] = model_class.objects.get(pk=lookup_id)
            except model_class.DoesNotExist:
                self.add_error(lookup_field, "لا يوجد طرف بهذا الرقم.")

        created_by = self.instance.created_by if self.instance.pk else self.initial.get("created_by")
        voucher_data = {
            field.name: cleaned_data.get(field.name)
            for field in Voucher._meta.fields
            if field.name in cleaned_data
        }
        voucher = Voucher(**voucher_data, created_by=created_by)
        try:
            voucher.clean()
        except ValidationError as exc:
            self.add_error(None, exc)
        return cleaned_data


class BakshaVoucherForm(forms.ModelForm):
    supplier_lookup_id = forms.IntegerField(label="رقم المورد", required=False, min_value=1)
    customer_lookup_id = forms.IntegerField(label="رقم العميل", required=False, min_value=1)
    owner_lookup_id = forms.IntegerField(label="رقم المالك", required=False, min_value=1)

    class Meta:
        model = BakshaVoucher
        fields = (
            "movement_type",
            "party_type",
            "supplier",
            "customer",
            "owner",
            "item",
            "date",
            "baksha_count",
            "notes",
        )
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
        labels = {
            "movement_type": "نوع حركة البكش",
            "party_type": "نوع الطرف",
            "supplier": "المورد",
            "customer": "العميل",
            "owner": "المالك",
            "item": "الصنف",
            "date": "التاريخ",
            "baksha_count": "عدد البكش",
            "notes": "ملاحظات",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["supplier"].queryset = Supplier.objects.all()
        self.fields["customer"].queryset = Customer.objects.all()
        self.fields["owner"].queryset = Owner.objects.all()
        self.fields["item"].queryset = Item.objects.all()
        self.fields["party_type"].choices = [
            choice for choice in self.fields["party_type"].choices if choice[0] != PartyTypeChoices.EXPENSE
        ]
        if self.instance and self.instance.pk:
            self.fields["supplier_lookup_id"].initial = self.instance.supplier_id
            self.fields["customer_lookup_id"].initial = self.instance.customer_id
            self.fields["owner_lookup_id"].initial = self.instance.owner_id

    def clean(self):
        cleaned_data = super().clean()
        lookup_map = {
            "supplier": (Supplier, "supplier_lookup_id"),
            "customer": (Customer, "customer_lookup_id"),
            "owner": (Owner, "owner_lookup_id"),
        }
        for field_name, (model_class, lookup_field) in lookup_map.items():
            lookup_id = cleaned_data.get(lookup_field)
            if not lookup_id:
                continue
            try:
                cleaned_data[field_name] = model_class.objects.get(pk=lookup_id)
            except model_class.DoesNotExist:
                self.add_error(lookup_field, "لا يوجد طرف بهذا الرقم.")

        created_by = self.instance.created_by if self.instance.pk else self.initial.get("created_by")
        voucher_data = {
            field.name: cleaned_data.get(field.name)
            for field in BakshaVoucher._meta.fields
            if field.name in cleaned_data
        }
        voucher = BakshaVoucher(**voucher_data, created_by=created_by)
        try:
            voucher.clean()
        except ValidationError as exc:
            self.add_error(None, exc)
        return cleaned_data
