from django.contrib import admin

from .models import JournalEntry


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ("entry_number", "date", "entry_type", "debit_account", "credit_account", "debit")
    list_filter = ("entry_type", "date")
    search_fields = ("entry_number", "reference_no", "description", "debit_account", "credit_account")
