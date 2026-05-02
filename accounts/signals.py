from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from core.choices import UserRoleChoices

from .models import User


ROLE_GROUPS = {
    UserRoleChoices.MANAGER: "مدير النظام",
    UserRoleChoices.ACCOUNTANT: "محاسب",
    UserRoleChoices.DATA_ENTRY: "موظف إدخال",
    UserRoleChoices.VIEWER: "مشاهدة فقط",
}


def _permission_filter(prefixes, app_labels):
    permissions = Permission.objects.none()
    for prefix in prefixes:
        permissions = permissions | Permission.objects.filter(
            content_type__app_label__in=app_labels,
            codename__startswith=prefix,
        )
    return permissions.distinct()


@receiver(post_migrate)
def create_default_groups(sender, **kwargs):
    relevant_apps = [
        "suppliers",
        "customers",
        "owners",
        "inventory",
        "expenses",
        "vouchers",
        "invoices",
        "accounting",
    ]

    manager_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS[UserRoleChoices.MANAGER])
    manager_group.permissions.set(
        Permission.objects.filter(content_type__app_label__in=relevant_apps + ["accounts"])
    )

    accountant_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS[UserRoleChoices.ACCOUNTANT])
    accountant_group.permissions.set(_permission_filter(("view_", "add_", "change_"), relevant_apps))

    entry_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS[UserRoleChoices.DATA_ENTRY])
    entry_group.permissions.set(
        _permission_filter(
            ("view_", "add_", "change_"),
            ["suppliers", "customers", "owners", "inventory", "expenses", "vouchers", "invoices"],
        )
    )

    viewer_group, _ = Group.objects.get_or_create(name=ROLE_GROUPS[UserRoleChoices.VIEWER])
    viewer_group.permissions.set(_permission_filter(("view_",), relevant_apps))


@receiver(post_save, sender=User)
def sync_user_group(sender, instance, **kwargs):
    group_name = ROLE_GROUPS.get(instance.role)
    if not group_name or instance.is_superuser:
        return

    role_group_names = list(ROLE_GROUPS.values())
    instance.groups.remove(*instance.groups.filter(name__in=role_group_names).exclude(name=group_name))
    group = Group.objects.filter(name=group_name).first()
    if group and not instance.groups.filter(pk=group.pk).exists():
        instance.groups.add(group)
