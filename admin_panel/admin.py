from django.contrib import admin

from .models import ActivityLog, SystemSettings


@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    list_display = ("system_name", "company_name", "currency", "items_per_page", "updated_at")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("action_type", "model_name", "object_repr", "user", "created_at")
    list_filter = ("action_type", "model_name", "created_at")
    search_fields = ("object_repr", "description", "user__username", "user__first_name", "user__last_name")
