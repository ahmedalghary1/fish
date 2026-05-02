from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class SalesInvoiceFormViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username="invoice_admin",
            password="invoice12345",
            email="invoice@example.com",
        )
        self.client.force_login(self.user)

    def test_create_view_renders_successfully(self):
        response = self.client.get(reverse("invoices:create"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "js/invoice-form.js")
