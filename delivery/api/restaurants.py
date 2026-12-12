"""Browsing restaurants and menus."""
from delivery.api.http import Response, handler, ok, require
from delivery.api.serializers import menu_item_json, restaurant_json
from delivery.repositories.restaurants import RestaurantRepository
from delivery.services.menus import MenuService


class RestaurantHandlers:
    def __init__(self, restaurants: RestaurantRepository, menus: MenuService):
        self.restaurants = restaurants
        self.menus = menus

    @handler
    def list_open(self) -> Response:
        return ok({"restaurants": [restaurant_json(r) for r in self.restaurants.list_open()]})

    @handler
    def menu(self, restaurant_id: int, query: str = "") -> Response:
        items = self.menus.search(restaurant_id, query) if query else self.menus.menu(restaurant_id)
        return ok({"items": [menu_item_json(i) for i in items]})

    @handler
    def sold_out(self, item_id: int, body: dict) -> Response:
        (sold_out,) = require(body, "sold_out")
        return ok(menu_item_json(self.menus.set_sold_out(item_id, bool(sold_out))))
