from decimal import Decimal

import django.core.validators
from django.db import migrations, models


def populate_invoice_quantities(apps, _schema_editor):
    SalesInvoice = apps.get_model("invoices", "SalesInvoice")
    SalesInvoiceItem = apps.get_model("invoices", "SalesInvoiceItem")
    for line in SalesInvoiceItem.objects.all():
        line.stock_qty = line.qty
        line.commission_total = line.qty * line.commission_per_unit
        line.save(update_fields=["stock_qty", "commission_total"])
    for invoice in SalesInvoice.objects.all():
        total = sum((line.commission_total for line in invoice.items.all()), Decimal("0.00"))
        invoice.total_commission = total
        invoice.save(update_fields=["total_commission"])


class Migration(migrations.Migration):

    dependencies = [
        ("invoices", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="salesinvoice",
            name="sale_type",
            field=models.CharField(
                choices=[("wholesale", "جملة"), ("retail", "تجزئة")],
                default="retail",
                max_length=20,
                verbose_name="نوع البيع",
            ),
        ),
        migrations.AddField(
            model_name="salesinvoice",
            name="total_commission",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                max_digits=12,
                validators=[django.core.validators.MinValueValidator(Decimal("0.00"))],
                verbose_name="إجمالي العمولة",
            ),
        ),
        migrations.AddField(
            model_name="salesinvoiceitem",
            name="sale_unit",
            field=models.CharField(
                choices=[("waqqa", "وئة"), ("baksha", "بكشة")],
                default="waqqa",
                max_length=20,
                verbose_name="وحدة البيع",
            ),
        ),
        migrations.AddField(
            model_name="salesinvoiceitem",
            name="stock_qty",
            field=models.DecimalField(
                decimal_places=3,
                default=Decimal("0.000"),
                max_digits=12,
                validators=[django.core.validators.MinValueValidator(Decimal("0.000"))],
                verbose_name="الكمية بالوئة",
            ),
        ),
        migrations.AddField(
            model_name="salesinvoiceitem",
            name="commission_per_unit",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                max_digits=12,
                validators=[django.core.validators.MinValueValidator(Decimal("0.00"))],
                verbose_name="عمولة الوحدة",
            ),
        ),
        migrations.AddField(
            model_name="salesinvoiceitem",
            name="commission_total",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                max_digits=12,
                verbose_name="إجمالي العمولة",
            ),
        ),
        migrations.RunPython(populate_invoice_quantities, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="salesinvoiceitem",
            name="packages_count",
        ),
    ]
