from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("suppliers", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="supplier",
            name="phone",
            field=models.CharField(blank=True, default="", max_length=30, verbose_name="رقم الهاتف"),
            preserve_default=False,
        ),
        migrations.RemoveField(
            model_name="supplier",
            name="status",
        ),
    ]
