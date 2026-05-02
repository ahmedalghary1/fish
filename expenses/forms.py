from django import forms

from .models import ExpenseType


class ExpenseTypeForm(forms.ModelForm):
    class Meta:
        model = ExpenseType
        fields = ("name", "status")
        labels = {
            "name": "اسم نوع المصروف",
            "status": "الحالة",
        }
