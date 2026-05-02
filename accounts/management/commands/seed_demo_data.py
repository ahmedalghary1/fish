from datetime import date, timedelta
from types import SimpleNamespace

from django.core.management.base import BaseCommand

from accounts.models import User
from core.choices import PartyTypeChoices, QuantityUnitChoices, SaleTypeChoices, UserRoleChoices, VoucherTypeChoices
from customers.models import Customer
from expenses.models import ExpenseType
from inventory.models import Item
from inventory.services import recalculate_item_quantity
from invoices.models import SalesInvoice
from invoices.services import save_invoice
from owners.models import Owner
from suppliers.models import Supplier
from vouchers.models import Voucher
from vouchers.services import save_voucher


class Command(BaseCommand):
    help = "Creates realistic demo users and fish-market showcase data."

    def handle(self, *args, **options):
        manager = self._ensure_user(
            username="admin",
            password="admin12345",
            first_name="مدير",
            last_name="النظام",
            role=UserRoleChoices.MANAGER,
            is_staff=True,
            is_superuser=True,
        )
        accountant = self._ensure_user(
            username="accountant",
            password="accountant123",
            first_name="سارة",
            last_name="الحسابات",
            role=UserRoleChoices.ACCOUNTANT,
            is_staff=True,
        )
        self._ensure_user(
            username="entry",
            password="entry12345",
            first_name="محمود",
            last_name="الإدخال",
            role=UserRoleChoices.DATA_ENTRY,
        )
        self._ensure_user(
            username="viewer",
            password="viewer12345",
            first_name="مستخدم",
            last_name="مشاهدة",
            role=UserRoleChoices.VIEWER,
        )

        suppliers = self._seed_suppliers()
        customers = self._seed_customers()
        self._seed_owners()
        expense_types = self._seed_expense_types()
        items = self._seed_items()

        self._seed_vouchers(accountant, suppliers, customers, expense_types)
        self._seed_invoices(accountant, customers, items)

        self.stdout.write(self.style.SUCCESS("Realistic fish-market demo data created successfully."))
        self.stdout.write(
            f"Suppliers: {Supplier.objects.count()} | Customers: {Customer.objects.count()} | "
            f"Items: {Item.objects.count()} | Vouchers: {Voucher.objects.count()} | Invoices: {SalesInvoice.objects.count()}"
        )
        self.stdout.write("admin / admin12345")
        self.stdout.write("accountant / accountant123")
        self.stdout.write("entry / entry12345")
        self.stdout.write("viewer / viewer12345")

    def _ensure_user(self, username, password, first_name, last_name, role, is_staff=False, is_superuser=False):
        user, _ = User.objects.get_or_create(username=username)
        user.first_name = first_name
        user.last_name = last_name
        user.role = role
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.set_password(password)
        user.save()
        return user

    def _seed_suppliers(self):
        records = [
            {"name": "سوق العبور للأسماك", "phone": "01000000001", "address": "القاهرة - سوق العبور", "opening_balance": 18500},
            {"name": "شركة أبو سالم للتوريد", "phone": "01000000002", "address": "الإسكندرية - بحري", "opening_balance": 9750},
            {"name": "مؤسسة البحر الأحمر للأسماك", "phone": "01000000003", "address": "السويس", "opening_balance": 6200},
            {"name": "الحاج رمضان لتجارة السمك", "phone": "01000000004", "address": "دمياط", "opening_balance": 4900},
            {"name": "النورس للتبريد والنقل", "phone": "01000000005", "address": "المنصورة", "opening_balance": 2400},
        ]
        suppliers = {}
        for payload in records:
            supplier, _ = Supplier.objects.update_or_create(name=payload["name"], defaults=payload)
            suppliers[payload["name"]] = supplier
        return suppliers

    def _seed_customers(self):
        records = [
            {"name": "أولاد شلبي للأسماك", "phone": "01100000001", "address": "شبرا الخيمة", "opening_balance": 12300},
            {"name": "عم حسن تاجر جملة", "phone": "01100000002", "address": "الجيزة", "opening_balance": 8600},
            {"name": "سوبر ماركت النخبة", "phone": "01100000003", "address": "مدينة نصر", "opening_balance": 3200},
            {"name": "مطعم سي فود السلطان", "phone": "01100000004", "address": "التجمع", "opening_balance": 5750},
            {"name": "رزق السمك قطاعي", "phone": "01100000005", "address": "حلوان", "opening_balance": 2100},
            {"name": "مطعم الشاطئ", "phone": "01100000006", "address": "المعادي", "opening_balance": 1950},
            {"name": "أبو ياسين لتجارة القطاعي", "phone": "01100000007", "address": "إمبابة", "opening_balance": 4400},
        ]
        customers = {}
        for payload in records:
            customer, _ = Customer.objects.update_or_create(name=payload["name"], defaults=payload)
            customers[payload["name"]] = customer
        return customers

    def _seed_owners(self):
        records = [
            {"name": "الحاج عبد الرحيم", "phone": "01200000001", "address": "القاهرة", "opening_balance": 25000},
            {"name": "محمد عبد الرحيم", "phone": "01200000002", "address": "القليوبية", "opening_balance": 12000},
        ]
        for payload in records:
            Owner.objects.update_or_create(name=payload["name"], defaults=payload)

    def _seed_expense_types(self):
        names = [
            "ثلج",
            "نقل",
            "عمالة يومية",
            "بنزين",
            "إيجار",
            "كهرباء",
            "تحميل وتنزيل",
            "صناديق وفوم",
        ]
        expense_types = {}
        for name in names:
            expense_type, _ = ExpenseType.objects.update_or_create(name=name, defaults={"status": "active"})
            expense_types[name] = expense_type
        return expense_types

    def _seed_items(self):
        records = [
            {
                "name": "بلطي ممتاز كبير",
                "item_number": "FISH-001",
                "current_qty": 140,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "بلطي وسط",
                "item_number": "FISH-002",
                "current_qty": 180,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "بوري كبير",
                "item_number": "FISH-003",
                "current_qty": 75,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "بوري وسط",
                "item_number": "FISH-004",
                "current_qty": 95,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "دنيس مزرعة",
                "item_number": "FISH-005",
                "current_qty": 48,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "قاروص مزرعة",
                "item_number": "FISH-006",
                "current_qty": 35,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "جمبري وسط",
                "item_number": "FISH-007",
                "current_qty": 28,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "جمبري جامبو",
                "item_number": "FISH-008",
                "current_qty": 14,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "سبيط",
                "item_number": "FISH-009",
                "current_qty": 22,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
            {
                "name": "مكرونة سويسي",
                "item_number": "FISH-010",
                "current_qty": 110,
                "quantity_unit": QuantityUnitChoices.WAQQA,
            },
        ]
        items = {}
        for payload in records:
            item, _ = Item.objects.update_or_create(name=payload["name"], defaults=payload)
            recalculate_item_quantity(item)
            items[payload["name"]] = item
        return items

    def _seed_vouchers(self, user, suppliers, customers, expense_types):
        today = date.today()
        voucher_payloads = [
            {
                "voucher_type": VoucherTypeChoices.RECEIPT,
                "party_type": PartyTypeChoices.CUSTOMER,
                "customer": customers["أولاد شلبي للأسماك"],
                "date": today - timedelta(days=2),
                "amount": 4500,
                "notes": "تحصيل من أولاد شلبي عن مبيعات الجملة خلال بداية الأسبوع",
            },
            {
                "voucher_type": VoucherTypeChoices.RECEIPT,
                "party_type": PartyTypeChoices.CUSTOMER,
                "customer": customers["عم حسن تاجر جملة"],
                "date": today - timedelta(days=1),
                "amount": 3000,
                "notes": "تحصيل دفعة من عم حسن قبل تحميل طلبية الصباح",
            },
            {
                "voucher_type": VoucherTypeChoices.PAYMENT,
                "party_type": PartyTypeChoices.SUPPLIER,
                "supplier": suppliers["شركة أبو سالم للتوريد"],
                "date": today - timedelta(days=1),
                "amount": 6200,
                "notes": "دفعة توريد لشحنة بوري وبلطي واردة من الإسكندرية",
            },
            {
                "voucher_type": VoucherTypeChoices.PAYMENT,
                "party_type": PartyTypeChoices.EXPENSE,
                "expense_type": expense_types["ثلج"],
                "date": today,
                "amount": 850,
                "notes": "شراء ثلج لحفظ البضاعة في فترة الظهيرة",
            },
            {
                "voucher_type": VoucherTypeChoices.PAYMENT,
                "party_type": PartyTypeChoices.EXPENSE,
                "expense_type": expense_types["نقل"],
                "date": today,
                "amount": 1200,
                "notes": "نقل البضاعة من سوق العبور إلى الشادر",
            },
            {
                "voucher_type": VoucherTypeChoices.PAYMENT,
                "party_type": PartyTypeChoices.EXPENSE,
                "expense_type": expense_types["عمالة يومية"],
                "date": today,
                "amount": 900,
                "notes": "أجرة عمال تنزيل وفرز وتحميل اليوم",
            },
        ]

        for payload in voucher_payloads:
            if Voucher.objects.filter(
                voucher_type=payload["voucher_type"],
                party_type=payload["party_type"],
                date=payload["date"],
                amount=payload["amount"],
                notes=payload["notes"],
            ).exists():
                continue
            voucher = Voucher(created_by=user, **payload)
            save_voucher(voucher, user)

    def _seed_invoices(self, user, customers, items):
        today = date.today()
        invoice_payloads = [
            {
                "customer": customers["أولاد شلبي للأسماك"],
                "sale_type": SaleTypeChoices.WHOLESALE,
                "date": today - timedelta(days=2),
                "discount": 150,
                "cash_paid": 3500,
                "notes": "بيع صباحي جملة لتجهيز محلات أولاد شلبي قبل ذروة السوق",
                "lines": [
                    {"item": items["بلطي ممتاز كبير"], "qty": 25, "sale_unit": QuantityUnitChoices.WAQQA, "price": 109, "discount": 0, "commission_per_unit": 1},
                    {"item": items["بوري وسط"], "qty": 14, "sale_unit": QuantityUnitChoices.WAQQA, "price": 119, "discount": 0, "commission_per_unit": 1},
                    {"item": items["مكرونة سويسي"], "qty": 20, "sale_unit": QuantityUnitChoices.WAQQA, "price": 80, "discount": 0, "commission_per_unit": 1},
                ],
            },
            {
                "customer": customers["مطعم سي فود السلطان"],
                "sale_type": SaleTypeChoices.RETAIL,
                "date": today - timedelta(days=1),
                "discount": 0,
                "cash_paid": 3363,
                "notes": "طلبية مطعم لأسماك مختارة وتجهيز مباشر للمطبخ",
                "lines": [
                    {"item": items["دنيس مزرعة"], "qty": 8, "sale_unit": QuantityUnitChoices.WAQQA, "price": 171, "discount": 0, "commission_per_unit": 1},
                    {"item": items["قاروص مزرعة"], "qty": 5, "sale_unit": QuantityUnitChoices.WAQQA, "price": 199, "discount": 0, "commission_per_unit": 1},
                    {"item": items["جمبري وسط"], "qty": 4, "sale_unit": QuantityUnitChoices.WAQQA, "price": 250, "discount": 0, "commission_per_unit": 1},
                ],
            },
            {
                "customer": customers["عم حسن تاجر جملة"],
                "sale_type": SaleTypeChoices.WHOLESALE,
                "date": today - timedelta(days=1),
                "discount": 200,
                "cash_paid": 2000,
                "notes": "بيع جملة مسائي لتاجر يعيد توزيع الكميات على محلات القطاعي",
                "lines": [
                    {"item": items["بلطي وسط"], "qty": 40, "sale_unit": QuantityUnitChoices.WAQQA, "price": 92, "discount": 0, "commission_per_unit": 1},
                    {"item": items["بوري كبير"], "qty": 18, "sale_unit": QuantityUnitChoices.WAQQA, "price": 133, "discount": 0, "commission_per_unit": 1},
                ],
            },
            {
                "customer": customers["رزق السمك قطاعي"],
                "sale_type": SaleTypeChoices.RETAIL,
                "date": today,
                "discount": 0,
                "cash_paid": 2226,
                "notes": "فاتورة قطاعي مختلطة قبل فترة المساء وتبديل المعروض",
                "lines": [
                    {"item": items["سبيط"], "qty": 6, "sale_unit": QuantityUnitChoices.WAQQA, "price": 226, "discount": 0, "commission_per_unit": 1},
                    {"item": items["مكرونة سويسي"], "qty": 10, "sale_unit": QuantityUnitChoices.WAQQA, "price": 87, "discount": 0, "commission_per_unit": 1},
                ],
            },
        ]

        for payload in invoice_payloads:
            if SalesInvoice.objects.filter(
                customer=payload["customer"],
                date=payload["date"],
                sale_type=payload["sale_type"],
                notes=payload["notes"],
            ).exists():
                continue
            self._create_demo_invoice(
                user=user,
                customer=payload["customer"],
                sale_type=payload["sale_type"],
                invoice_date=payload["date"],
                discount=payload["discount"],
                cash_paid=payload["cash_paid"],
                notes=payload["notes"],
                lines=payload["lines"],
            )

    def _create_demo_invoice(self, user, customer, sale_type, invoice_date, discount, cash_paid, notes, lines):
        invoice = SalesInvoice(
            date=invoice_date,
            customer=customer,
            sale_type=sale_type,
            notes=notes,
            created_by=user,
        )
        form = SimpleNamespace(cleaned_data={"discount": discount, "cash_paid": cash_paid})
        formset = SimpleNamespace(
            forms=[
                SimpleNamespace(
                    cleaned_data={
                        "item": line["item"],
                        "qty": line["qty"],
                        "sale_unit": line["sale_unit"],
                        "price": line["price"],
                        "discount": line["discount"],
                        "commission_per_unit": line["commission_per_unit"],
                        "DELETE": False,
                    }
                )
                for line in lines
            ]
        )
        save_invoice(invoice, form, formset, user)
