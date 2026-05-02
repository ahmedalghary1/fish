from accounting.models import JournalEntry
from core.choices import JournalEntryTypeChoices, PartyTypeChoices, VoucherTypeChoices
from core.utils import next_document_number


def _create_entry(**kwargs):
    kwargs["entry_number"] = next_document_number(JournalEntry, "entry_number", "JNL-")
    return JournalEntry.objects.create(**kwargs)


def replace_journal_entries_for_voucher(voucher):
    JournalEntry.objects.filter(related_voucher=voucher).delete()

    if voucher.voucher_type == VoucherTypeChoices.RECEIPT:
        debit_account = "الصندوق"
        credit_account = voucher.party_name
        entry_type = JournalEntryTypeChoices.RECEIPT
    else:
        debit_account = voucher.party_name
        credit_account = "الصندوق"
        entry_type = JournalEntryTypeChoices.PAYMENT

    if voucher.party_type == PartyTypeChoices.EXPENSE:
        debit_account = f"مصروفات - {voucher.party_name}"
        credit_account = "الصندوق"

    _create_entry(
        date=voucher.date,
        entry_type=entry_type,
        reference_no=voucher.voucher_number,
        description=f"{voucher.get_voucher_type_display()} - {voucher.get_party_type_display()} - {voucher.party_name}",
        debit_account=debit_account,
        credit_account=credit_account,
        debit=voucher.amount,
        credit=voucher.amount,
        related_voucher=voucher,
    )


def replace_journal_entries_for_invoice(invoice):
    JournalEntry.objects.filter(related_invoice=invoice).delete()

    if invoice.cash_paid > 0:
        _create_entry(
            date=invoice.date,
            entry_type=JournalEntryTypeChoices.SALES,
            reference_no=invoice.invoice_number,
            description=f"تحصيل نقدي من فاتورة بيع للعميل {invoice.customer.name}",
            debit_account="الصندوق",
            credit_account="المبيعات",
            debit=invoice.cash_paid,
            credit=invoice.cash_paid,
            related_invoice=invoice,
        )

    if invoice.remaining > 0:
        _create_entry(
            date=invoice.date,
            entry_type=JournalEntryTypeChoices.SALES,
            reference_no=invoice.invoice_number,
            description=f"بيع آجل للعميل {invoice.customer.name}",
            debit_account=f"ذمم العملاء - {invoice.customer.name}",
            credit_account="المبيعات",
            debit=invoice.remaining,
            credit=invoice.remaining,
            related_invoice=invoice,
        )
