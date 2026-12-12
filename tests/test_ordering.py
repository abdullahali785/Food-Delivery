import unittest

from delivery.domain.errors import InvalidOrder, RestaurantClosed
from delivery.domain.models import OrderStatus
from tests.helpers import fresh_app


class OrderFlowTest(unittest.TestCase):
    def setUp(self):
        self.app = fresh_app(self)
        self.orders = self.app.orders

    def test_happy_path(self):
        order = self.orders.place_order(1, 1, [(1, 2), (2, 1)], "WELCOME10")
        self.assertEqual(order.status, OrderStatus.PLACED)
        self.orders.accept(order.id)
        ready = self.orders.mark_ready(order.id)
        self.assertIsNotNone(ready.courier_id)
        self.orders.mark_picked_up(order.id)
        done = self.orders.mark_delivered(order.id)
        self.assertEqual(done.status, OrderStatus.DELIVERED)
        self.assertTrue(any("delivered" in text for _, _, text in self.app.sms.outbox))

    def test_closed_restaurant(self):
        with self.assertRaises(RestaurantClosed):
            self.orders.place_order(1, 3, [(7, 1)])

    def test_item_from_another_restaurant(self):
        with self.assertRaises(InvalidOrder):
            self.orders.place_order(1, 1, [(4, 1)])

    def test_cannot_skip_states(self):
        order = self.orders.place_order(1, 2, [(4, 1)])
        with self.assertRaises(InvalidOrder):
            self.orders.mark_delivered(order.id)

    def test_cancel_refunds(self):
        order = self.orders.place_order(2, 2, [(5, 2)])
        self.orders.cancel(order.id)
        self.assertEqual(sum(self.app.gateway.charges.values()), 0)


if __name__ == "__main__":
    unittest.main()
