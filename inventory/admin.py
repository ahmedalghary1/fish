from django.contrib import admin

from .models import Item, StockMovement


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "item_number", "name", "current_qty", "quantity_unit")
    list_filter = ("quantity_unit",)
    search_fields = ("id", "item_number", "name")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("item", "movement_type", "movement_date", "quantity_in", "quantity_out", "balance_after", "total_value")
    list_filter = ("movement_type", "movement_date")
    search_fields = ("item__name", "reference")
