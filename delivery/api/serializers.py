"""Domain objects to JSON-ready dicts. Money is sent as a display string and as cents."""
from delivery.domain.models import Courier, MenuItem, Order, Restaurant
from delivery.domain.money import Money


def money(m: Money) -> dict:
    return {"cents": m.cents, "display": str(m), "currency": m.currency}


def order_json(order: Order) -> dict:
    body = {
        "id": order.id,
        "status": order.status.value,
        "restaurant_id": order.restaurant_id,
        "courier_id": order.courier_id,
        "lines": [{"item_id": l.item_id, "name": l.name, "quantity": l.quantity, "amount": money(l.amount)}
                  for l in order.lines],
    }
    if order.quote:
        q = order.quote
        body["totals"] = {"subtotal": money(q.subtotal), "discount": money(q.discount),
                          "delivery_fee": money(q.delivery_fee), "service_fee": money(q.service_fee),
                          "tax": money(q.tax), "tip": money(q.tip), "total": money(q.total)}
    return body


def restaurant_json(r: Restaurant) -> dict:
    return {"id": r.id, "name": r.name, "open": r.is_open, "prep_minutes": r.prep_minutes}


def menu_item_json(item: MenuItem) -> dict:
    return {"id": item.id, "name": item.name, "price": money(item.price), "available": item.available}


def courier_json(c: Courier) -> dict:
    return {"id": c.id, "name": c.name, "vehicle": c.vehicle, "busy": c.current_order_id is not None}
