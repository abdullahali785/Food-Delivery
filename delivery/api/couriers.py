"""Endpoints for the courier app: location pings and the current job."""
from delivery.api.http import Response, handler, ok, require
from delivery.api.serializers import courier_json, order_json
from delivery.db.connection import get_db
from delivery.repositories.couriers import CourierRepository
from delivery.services.ordering import OrderService


class CourierHandlers:
    def __init__(self, couriers: CourierRepository, orders: OrderService):
        self.couriers = couriers
        self.orders = orders

    @handler
    def me(self, courier_id: int) -> Response:
        courier = self.couriers.get(courier_id)
        body = courier_json(courier)
        if courier.current_order_id:
            body["job"] = order_json(self.orders.get(courier.current_order_id))
        return ok(body)

    @handler
    def ping(self, courier_id: int, body: dict) -> Response:
        lat, lng = (float(v) for v in require(body, "lat", "lng"))
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise ValueError("coordinates out of range")
        get_db().execute("UPDATE couriers SET lat = ?, lng = ? WHERE id = ?", (lat, lng, courier_id))
        return ok({"ok": True})

    @handler
    def picked_up(self, courier_id: int, order_id: int) -> Response:
        return ok(order_json(self.orders.mark_picked_up(order_id)))
