from django.conf import settings
from django.db.utils import OperationalError, ProgrammingError

from .services import get_system_settings


def admin_panel_context(request):
    try:
        system_settings = get_system_settings()
        app_display_name = system_settings.system_name or settings.APP_DISPLAY_NAME
    except (OperationalError, ProgrammingError):
        system_settings = None
        app_display_name = settings.APP_DISPLAY_NAME

    user = getattr(request, "user", None)
    has_admin_panel_access = bool(
        user
        and user.is_authenticated
        and (user.is_superuser or getattr(user, "role", "") == "manager" or user.groups.filter(name="مدير النظام").exists())
    )

    return {
        "SYSTEM_SETTINGS": system_settings,
        "APP_DISPLAY_NAME": app_display_name,
        "HAS_ADMIN_PANEL_ACCESS": has_admin_panel_access,
    }
