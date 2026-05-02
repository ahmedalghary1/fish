from decimal import Decimal


def recalculate_item_quantity(item):
    latest_movement = item.movements.order_by("-created_at", "-id").first()
    if latest_movement is None:
        return item.current_qty
    item.current_qty = Decimal(latest_movement.balance_after)
    item.save(update_fields=["current_qty", "updated_at"])
    return item.current_qty
