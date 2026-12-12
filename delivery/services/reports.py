"""Numbers for the operations dashboard."""
from collections import Counter

from delivery.domain.models import Order, OrderStatus
from delivery.domain.money import Money, total
from delivery.repositories.orders import OrderRepository


class ReportService:
    def __init__(self, orders: OrderRepository):
        self.orders = orders

    def live_board(self) -> dict:
        """Active orders grouped by status, for the ops screen."""
        active = self.orders.active()
        counts = Counter(order.status.value for order in active)
        waiting = [order.id for order in active if order.status == OrderStatus.READY and order.courier_id is None]
        return {"by_status": dict(counts), "waiting_for_courier": waiting}

    def revenue(self, orders: list[Order]) -> Money:
        delivered = [o for o in orders if o.status == OrderStatus.DELIVERED and o.quote]
        return total(o.quote.total for o in delivered)


def export_orders_csv(orders: list[Order]) -> str:
    rows = ["id,customer,restaurant,status,total"]
    for o in orders:
        amount = o.quote.total if o.quote else Money.zero()
        rows.append(f"{o.id},{o.customer_id},{o.restaurant_id},{o.status.value},{amount}")
    return "\n".join(rows)
