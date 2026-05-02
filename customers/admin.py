from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone", "opening_balance", "created_at")
    search_fields = ("id", "name", "phone", "address")
