from django.db import transaction

from .models import ActivityLog, SystemSettings


@transaction.atomic
def log_activity(
    *,
    user=None,
    action_type,
    model_name="",
    object_id="",
    object_repr="",
    description="",
    ip_address=None,
):
    return ActivityLog.objects.create(
        user=user,
        action_type=action_type,
        model_name=model_name,
        object_id=str(object_id or ""),
        object_repr=object_repr or "",
        description=description or "",
        ip_address=ip_address,
    )


def get_system_settings():
    settings_obj = SystemSettings.objects.order_by("id").first()
    if settings_obj:
        return settings_obj
    return SystemSettings.objects.create()
