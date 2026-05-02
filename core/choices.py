from django.db import models


class StatusChoices(models.TextChoices):
    ACTIVE = "active", "جاري"
    INACTIVE = "inactive", "متوقف"


class VoucherTypeChoices(models.TextChoices):
    RECEIPT = "receipt", "قبض"
    PAYMENT = "payment", "صرف"


class BakshaMovementTypeChoices(models.TextChoices):
    IN = "in", "دخول بكش"
    OUT = "out", "خروج بكش"


class PartyTypeChoices(models.TextChoices):
    SUPPLIER = "supplier", "مورد"
    CUSTOMER = "customer", "عميل"
    OWNER = "owner", "مالك"
    EXPENSE = "expense", "مصروف"


class SaleTypeChoices(models.TextChoices):
    WHOLESALE = "wholesale", "جملة"
    RETAIL = "retail", "تجزئة"


class QuantityUnitChoices(models.TextChoices):
    WAQQA = "waqqa", "وئة"
    BAKSHA = "baksha", "بكشة"


class JournalEntryTypeChoices(models.TextChoices):
    SALES = "sales_invoice", "فاتورة بيع"
    RECEIPT = "receipt_voucher", "سند قبض"
    PAYMENT = "payment_voucher", "سند صرف"


class StockMovementTypeChoices(models.TextChoices):
    OPENING = "opening", "رصيد افتتاحي"
    SALE = "sale", "بيع"
    ADJUSTMENT = "adjustment", "تسوية"


class UserRoleChoices(models.TextChoices):
    MANAGER = "manager", "مدير النظام"
    ACCOUNTANT = "accountant", "محاسب"
    DATA_ENTRY = "data_entry", "موظف إدخال"
    VIEWER = "viewer", "مشاهدة فقط"
