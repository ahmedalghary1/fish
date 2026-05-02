from django.contrib import admin

from .models import SalesInvoice, SalesInvoiceItem


class SalesInvoiceItemInline(admin.TabularInline):
    model = SalesInvoiceItem
    extra = 0


@admin.register(SalesInvoice)
class SalesInvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "date", "customer", "net_total", "total_commission", "cash_paid", "remaining")
    list_filter = ("date", "sale_type")
    search_fields = ("invoice_number", "customer__name", "notes")
    inlines = [SalesInvoiceItemInline]
