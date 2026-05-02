from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField("تاريخ الإنشاء", auto_now_add=True)
    updated_at = models.DateTimeField("تاريخ التحديث", auto_now=True)

    class Meta:
        abstract = True


class NamedStatusModel(TimeStampedModel):
    name = models.CharField("الاسم", max_length=255, unique=True)
    status = models.CharField("الحالة", max_length=20, choices=(), default="")

    class Meta:
        abstract = True
