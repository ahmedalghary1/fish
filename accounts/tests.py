from django.test import Client, TestCase
from django.urls import reverse

from core.choices import UserRoleChoices

from .models import User


class LogoutFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="logout_user",
            password="logout12345",
            role=UserRoleChoices.MANAGER,
        )
        self.client = Client()

    def test_logout_clears_session_and_redirects_to_login(self):
        self.client.login(username="logout_user", password="logout12345")
        response = self.client.post(reverse("accounts:logout"), follow=False)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_get_is_not_allowed(self):
        self.client.login(username="logout_user", password="logout12345")
        response = self.client.get(reverse("accounts:logout"), follow=False)

        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
