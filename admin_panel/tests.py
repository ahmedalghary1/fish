from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import User
from core.choices import UserRoleChoices

from .services import get_system_settings


class AdminPanelAccessTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            username="manager",
            password="manager12345",
            role=UserRoleChoices.MANAGER,
            is_staff=True,
        )
        self.viewer = User.objects.create_user(
            username="viewer_test",
            password="viewer12345",
            role=UserRoleChoices.VIEWER,
        )
        self.client = Client()

    def test_manager_can_access_admin_panel_dashboard(self):
        self.client.login(username="manager", password="manager12345")
        response = self.client.get(reverse("admin_panel:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "لوحة الأدمن")

    def test_viewer_cannot_access_admin_panel_dashboard(self):
        self.client.login(username="viewer_test", password="viewer12345")
        response = self.client.get(reverse("admin_panel:dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_system_settings_singleton_is_available(self):
        settings_obj = get_system_settings()
        self.assertIsNotNone(settings_obj.pk)
