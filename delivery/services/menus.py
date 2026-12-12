"""Menus as customers see them, and sold-out switches for restaurants."""
from delivery.domain.models import MenuItem
from delivery.repositories.restaurants import RestaurantRepository


class MenuService:
    def __init__(self, restaurants: RestaurantRepository):
        self.restaurants = restaurants

    def menu(self, restaurant_id: int) -> list[MenuItem]:
        self.restaurants.get(restaurant_id)          # 404 for an unknown restaurant
        return self.restaurants.menu(restaurant_id)

    def search(self, restaurant_id: int, text: str) -> list[MenuItem]:
        needle = text.strip().lower()
        return [item for item in self.menu(restaurant_id) if needle in item.name.lower()]

    def set_sold_out(self, item_id: int, sold_out: bool) -> MenuItem:
        self.restaurants.set_item_available(item_id, not sold_out)
        return self.restaurants.menu_item(item_id)
