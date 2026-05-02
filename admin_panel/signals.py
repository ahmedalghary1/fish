from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import ActivityLog, SystemSettings
from .request_context import get_current_request
from .services import get_system_settings, log_activity


TRACKED_MODELS = {
    ("accounts", "user"),
    ("suppliers", "supplier"),
    ("customers", "customer"),
    ("owners", "owner"),
    ("inventory", "item"),
    ("expenses", "expensetype"),
    ("vouchers", "voucher"),
    ("invoices", "salesinvoice"),
    ("admin_panel", "systemsettings"),
}


def _is_trackable(instance):
    opts = instance._meta
    if (opts.app_label, opts.model_name) == ("admin_panel", "activitylog"):
        return False
    return (opts.app_label, opts.model_name) in TRACKED_MODELS


def _request_payload():
    request = get_current_request()
    if not request:
        return None, None

    user = request.user if getattr(request, "user", None) and request.user.is_authenticated else None
    ip = request.META.get("REMOTE_ADDR")
    return user, ip


@receiver(post_save)
def track_model_save(sender, instance, created, **kwargs):
    if not _is_trackable(instance):
        return

    user, ip = _request_payload()
    if user is None:
        return

    log_activity(
        user=user,
        action_type=ActivityLog.ACTION_CREATE if created else ActivityLog.ACTION_UPDATE,
        model_name=instance._meta.verbose_name,
        object_id=instance.pk,
        object_repr=str(instance),
        description=f"{'إنشاء' if created else 'تحديث'} {instance._meta.verbose_name}: {instance}",
        ip_address=ip,
    )


@receiver(post_delete)
def track_model_delete(sender, instance, **kwargs):
    if not _is_trackable(instance):
        return

    user, ip = _request_payload()
    if user is None:
        return

    log_activity(
        user=user,
        action_type=ActivityLog.ACTION_DELETE,
        model_name=instance._meta.verbose_name,
        object_id=instance.pk,
        object_repr=str(instance),
        description=f"حذف {instance._meta.verbose_name}: {instance}",
        ip_address=ip,
    )


@receiver(user_logged_in)
def handle_user_login(sender, request, user, **kwargs):
    get_system_settings()
    log_activity(
        user=user,
        action_type=ActivityLog.ACTION_LOGIN,
        model_name="auth",
        object_id=user.pk,
        object_repr=str(user),
        description="تم تسجيل الدخول إلى النظام",
        ip_address=request.META.get("REMOTE_ADDR"),
    )


@receiver(user_logged_out)
def handle_user_logout(sender, request, user, **kwargs):
    if not user:
        return
    log_activity(
        user=user,
        action_type=ActivityLog.ACTION_LOGOUT,
        model_name="auth",
        object_id=user.pk,
        object_repr=str(user),
        description="تم تسجيل الخروج من النظام",
        ip_address=request.META.get("REMOTE_ADDR") if request else None,
    )
