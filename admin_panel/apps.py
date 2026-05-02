from django.apps import AppConfig


class AdminPanelConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "admin_panel"
    verbose_name = "لوحة الأدمن المخصصة"

    def ready(self):
        from . import signals  # noqa: F401
