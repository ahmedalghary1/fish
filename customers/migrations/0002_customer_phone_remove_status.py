from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("customers", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="customer",
            name="phone",
            field=models.CharField(blank=True, default="", max_length=30, verbose_name="رقم الهاتف"),
            preserve_default=False,
        ),
        migrations.RemoveField(
            model_name="customer",
            name="status",
        ),
    ]
