from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from accounts.signals import ROLE_GROUPS
from core.choices import UserRoleChoices

from .services import get_system_settings


class AdminPanelAccessMixin(LoginRequiredMixin, UserPassesTestMixin):
    raise_exception = True

    def test_func(self):
        user = self.request.user
        return bool(
            user.is_authenticated
            and (
                user.is_superuser
                or user.role == UserRoleChoices.MANAGER
                or user.groups.filter(name=ROLE_GROUPS[UserRoleChoices.MANAGER]).exists()
            )
        )


class AdminPanelPaginationMixin:
    def get_paginate_by(self, queryset):
        return get_system_settings().items_per_page
