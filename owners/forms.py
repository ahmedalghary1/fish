from django import forms

from .models import Owner


class OwnerForm(forms.ModelForm):
    class Meta:
        model = Owner
        fields = ("name", "phone", "address", "opening_balance")
        labels = {
            "name": "اسم المالك",
            "phone": "رقم الهاتف",
            "address": "العنوان",
            "opening_balance": "الرصيد الافتتاحي",
        }
