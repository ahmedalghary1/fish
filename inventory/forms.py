from django import forms

from core.utils import from_waqqa_quantity, to_waqqa_quantity

from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = (
            "name",
            "item_number",
            "current_qty",
            "quantity_unit",
        )
        labels = {
            "name": "اسم الصنف",
            "item_number": "رقم الصنف",
            "current_qty": "الكمية",
            "quantity_unit": "وحدة القياس",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and not self.is_bound:
            self.initial["current_qty"] = from_waqqa_quantity(
                self.instance.current_qty,
                self.instance.quantity_unit,
            )

    def clean(self):
        cleaned_data = super().clean()
        quantity = cleaned_data.get("current_qty")
        unit = cleaned_data.get("quantity_unit")
        if quantity is not None and unit:
            cleaned_data["current_qty"] = to_waqqa_quantity(quantity, unit)
        return cleaned_data
