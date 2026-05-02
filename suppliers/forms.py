from django import forms

from .models import Supplier


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ("name", "phone", "address", "opening_balance")
        labels = {
            "name": "اسم المورد",
            "phone": "رقم الهاتف",
            "address": "العنوان",
            "opening_balance": "الرصيد الافتتاحي",
        }
