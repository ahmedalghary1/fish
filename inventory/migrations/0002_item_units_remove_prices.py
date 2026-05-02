from decimal import Decimal

import django.core.validators
from django.db import migrations, models


def populate_item_numbers(apps, _schema_editor):
    Item = apps.get_model("inventory", "Item")
    for item in Item.objects.order_by("id"):
        if not item.item_number:
            item.item_number = f"ITM-{item.pk:04d}"
            item.save(update_fields=["item_number"])


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="item",
            name="item_number",
            field=models.CharField(blank=True, max_length=50, null=True, verbose_name="رقم الصنف"),
        ),
        migrations.AddField(
            model_name="item",
            name="quantity_unit",
            field=models.CharField(
                choices=[("waqqa", "وئة"), ("baksha", "بكشة")],
                default="waqqa",
                max_length=20,
                verbose_name="وحدة القياس",
            ),
        ),
        migrations.AddField(
            model_name="stockmovement",
            name="unit_price",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                max_digits=12,
                validators=[django.core.validators.MinValueValidator(Decimal("0.00"))],
                verbose_name="سعر الوحدة",
            ),
        ),
        migrations.AddField(
            model_name="stockmovement",
            name="total_value",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                max_digits=12,
                validators=[django.core.validators.MinValueValidator(Decimal("0.00"))],
                verbose_name="إجمالي القيمة",
            ),
        ),
        migrations.RunPython(populate_item_numbers, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="item",
            name="item_number",
            field=models.CharField(max_length=50, unique=True, verbose_name="رقم الصنف"),
        ),
        migrations.AlterField(
            model_name="item",
            name="current_qty",
            field=models.DecimalField(
                decimal_places=3,
                default=Decimal("0.000"),
                max_digits=12,
                validators=[django.core.validators.MinValueValidator(Decimal("0.000"))],
                verbose_name="الكمية بالوئة",
            ),
        ),
        migrations.AlterModelOptions(
            name="item",
            options={"ordering": ("item_number", "name"), "verbose_name": "صنف", "verbose_name_plural": "الأصناف"},
        ),
        migrations.RemoveField(model_name="item", name="wholesale_price"),
        migrations.RemoveField(model_name="item", name="retail_price"),
        migrations.RemoveField(model_name="item", name="purchase_price"),
        migrations.RemoveField(model_name="item", name="fair_price"),
        migrations.RemoveField(model_name="item", name="opening_qty"),
        migrations.RemoveField(model_name="item", name="opening_value"),
        migrations.RemoveField(model_name="item", name="min_stock_level"),
        migrations.RemoveField(model_name="item", name="printable"),
        migrations.RemoveField(model_name="item", name="status"),
    ]
