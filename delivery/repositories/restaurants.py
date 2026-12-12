from delivery.domain.models import MenuItem, Restaurant
from delivery.domain.money import Money
from delivery.repositories.base import Repository


class RestaurantRepository(Repository):
    table = "restaurants"

    @staticmethod
    def _to_restaurant(row) -> Restaurant:
        return Restaurant(row["id"], row["name"], row["lat"], row["lng"], bool(row["is_open"]), row["prep_minutes"])

    @staticmethod
    def _to_item(row) -> MenuItem:
        return MenuItem(row["id"], row["restaurant_id"], row["name"], Money(row["price_cents"]), bool(row["available"]))

    def get(self, restaurant_id: int) -> Restaurant:
        return self._to_restaurant(self._one("SELECT * FROM restaurants WHERE id = ?", (restaurant_id,), "restaurant"))

    def list_open(self) -> list[Restaurant]:
        return [self._to_restaurant(r) for r in self.db.query("SELECT * FROM restaurants WHERE is_open = 1 ORDER BY name")]

    def menu(self, restaurant_id: int, only_available: bool = True) -> list[MenuItem]:
        sql = "SELECT * FROM menu_items WHERE restaurant_id = ?"
        if only_available:
            sql += " AND available = 1"
        return [self._to_item(r) for r in self.db.query(sql + " ORDER BY id", (restaurant_id,))]

    def menu_item(self, item_id: int) -> MenuItem:
        return self._to_item(self._one("SELECT * FROM menu_items WHERE id = ?", (item_id,), "menu item"))

    def set_item_available(self, item_id: int, available: bool) -> None:
        self.db.execute("UPDATE menu_items SET available = ? WHERE id = ?", (int(available), item_id))

    def set_open(self, restaurant_id: int, is_open: bool) -> None:
        self.db.execute("UPDATE restaurants SET is_open = ? WHERE id = ?", (int(is_open), restaurant_id))
