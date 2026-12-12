from typing import Optional

from delivery.domain.models import Courier
from delivery.repositories.base import Repository


class CourierRepository(Repository):
    table = "couriers"

    @staticmethod
    def _to_courier(row) -> Courier:
        return Courier(row["id"], row["name"], row["phone"], row["vehicle"], row["lat"], row["lng"],
                       bool(row["active"]), row["current_order_id"])

    def get(self, courier_id: int) -> Courier:
        return self._to_courier(self._one("SELECT * FROM couriers WHERE id = ?", (courier_id,), "courier"))

    def available(self) -> list[Courier]:
        rows = self.db.query("SELECT * FROM couriers WHERE active = 1 AND current_order_id IS NULL")
        return [self._to_courier(r) for r in rows]

    def set_location(self, courier_id: int, lat: float, lng: float) -> None:
        self.db.execute("UPDATE couriers SET lat = ?, lng = ? WHERE id = ?", (lat, lng, courier_id))

    def set_current_order(self, courier_id: int, order_id: Optional[int]) -> None:
        self.db.execute("UPDATE couriers SET current_order_id = ? WHERE id = ?", (order_id, courier_id))
