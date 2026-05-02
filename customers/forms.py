from django import forms

from .models import Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ("name", "phone", "address", "opening_balance")
        labels = {
            "name": "اسم العميل",
            "phone": "رقم الهاتف",
            "address": "العنوان",
            "opening_balance": "الرصيد الافتتاحي",
        }
