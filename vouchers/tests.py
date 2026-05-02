from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class VoucherFormViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username="voucher_admin",
            password="voucher12345",
            email="voucher@example.com",
        )
        self.client.force_login(self.user)

    def test_create_view_renders_successfully(self):
        response = self.client.get(reverse("vouchers:create"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "js/voucher-form.js")
