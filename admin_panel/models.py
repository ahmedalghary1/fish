from django.conf import settings
from django.db import models


class SystemSettings(models.Model):
    system_name = models.CharField("اسم النظام", max_length=255, default="نظام السمكة للمحاسبة والمخزون")
    logo = models.ImageField("شعار النظام", upload_to="system/", blank=True, null=True)
    company_name = models.CharField("اسم الشركة", max_length=255, blank=True)
    phone = models.CharField("رقم الهاتف", max_length=50, blank=True)
    address = models.TextField("العنوان", blank=True)
    currency = models.CharField("العملة الافتراضية", max_length=20, default="جنيه")
    print_footer = models.CharField("تذييل الطباعة", max_length=255, blank=True)
    items_per_page = models.PositiveIntegerField("عدد العناصر في كل صفحة", default=12)
    accent_color = models.CharField("لون الواجهة", max_length=20, default="#0f766e")
    created_at = models.DateTimeField("تاريخ الإنشاء", auto_now_add=True)
    updated_at = models.DateTimeField("تاريخ التحديث", auto_now=True)

    class Meta:
        verbose_name = "إعدادات النظام"
        verbose_name_plural = "إعدادات النظام"

    def __str__(self):
        return self.system_name


class ActivityLog(models.Model):
    ACTION_LOGIN = "login"
    ACTION_LOGOUT = "logout"
    ACTION_CREATE = "create"
    ACTION_UPDATE = "update"
    ACTION_DELETE = "delete"
    ACTION_EXPORT = "export"
    ACTION_SECURITY = "security"

    ACTION_CHOICES = [
        (ACTION_LOGIN, "تسجيل دخول"),
        (ACTION_LOGOUT, "تسجيل خروج"),
        (ACTION_CREATE, "إضافة"),
        (ACTION_UPDATE, "تعديل"),
        (ACTION_DELETE, "حذف"),
        (ACTION_EXPORT, "تصدير"),
        (ACTION_SECURITY, "عملية صلاحيات"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_logs",
        verbose_name="المستخدم",
    )
    action_type = models.CharField("نوع العملية", max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField("اسم النموذج", max_length=120, blank=True)
    object_id = models.CharField("معرف العنصر", max_length=120, blank=True)
    object_repr = models.CharField("وصف العنصر", max_length=255, blank=True)
    description = models.TextField("الوصف", blank=True)
    ip_address = models.GenericIPAddressField("عنوان IP", null=True, blank=True)
    created_at = models.DateTimeField("وقت العملية", auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-id")
        verbose_name = "سجل نشاط"
        verbose_name_plural = "سجل النشاط"

    def __str__(self):
        return f"{self.get_action_type_display()} - {self.model_name}"
