from django.contrib import admin

from .models import BakshaVoucher, Voucher


@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display = ("voucher_number", "date", "voucher_type", "party_type", "party_name", "amount")
    list_filter = ("voucher_type", "party_type", "date")
    search_fields = ("voucher_number", "notes", "supplier__name", "customer__name", "owner__name", "expense_type__name")


@admin.register(BakshaVoucher)
class BakshaVoucherAdmin(admin.ModelAdmin):
    list_display = ("voucher_number", "date", "movement_type", "item", "party_type", "party_name", "baksha_count")
    list_filter = ("movement_type", "party_type", "date")
    search_fields = ("voucher_number", "notes", "item__name", "supplier__name", "customer__name", "owner__name")
