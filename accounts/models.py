from django.contrib.auth.models import AbstractUser
from django.db import models

from core.choices import UserRoleChoices


class User(AbstractUser):
    role = models.CharField(
        "الدور الوظيفي",
        max_length=30,
        choices=UserRoleChoices.choices,
        default=UserRoleChoices.VIEWER,
    )

    class Meta:
        verbose_name = "مستخدم"
        verbose_name_plural = "المستخدمون"

    def __str__(self):
        return self.get_full_name() or self.username
