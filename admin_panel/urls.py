from django.urls import path

from .views import (
    ActivityLogListView,
    AdminPanelHomeView,
    AdminProfileView,
    AdminUserCreateView,
    AdminUserDeleteView,
    AdminUserListView,
    AdminUserPasswordChangeView,
    AdminUserToggleStatusView,
    AdminUserUpdateView,
    BackupExportView,
    BackupHubView,
    RoleCreateView,
    RoleListView,
    RoleUpdateView,
    SystemSettingsView,
)


app_name = "admin_panel"

urlpatterns = [
    path("", AdminPanelHomeView.as_view(), name="dashboard"),
    path("users/", AdminUserListView.as_view(), name="users"),
    path("users/create/", AdminUserCreateView.as_view(), name="user-create"),
    path("users/<int:pk>/edit/", AdminUserUpdateView.as_view(), name="user-edit"),
    path("users/<int:pk>/toggle-status/", AdminUserToggleStatusView.as_view(), name="user-toggle-status"),
    path("users/<int:pk>/delete/", AdminUserDeleteView.as_view(), name="user-delete"),
    path("users/<int:pk>/password/", AdminUserPasswordChangeView.as_view(), name="user-password"),
    path("roles/", RoleListView.as_view(), name="roles"),
    path("roles/create/", RoleCreateView.as_view(), name="role-create"),
    path("roles/<int:pk>/edit/", RoleUpdateView.as_view(), name="role-edit"),
    path("settings/", SystemSettingsView.as_view(), name="settings"),
    path("activity-log/", ActivityLogListView.as_view(), name="activity-log"),
    path("backups/", BackupHubView.as_view(), name="backups"),
    path("backups/export/", BackupExportView.as_view(), name="backup-export"),
    path("profile/", AdminProfileView.as_view(), name="profile"),
]
