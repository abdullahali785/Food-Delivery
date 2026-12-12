import unittest

from tests.helpers import fresh_app


class LoyaltyTest(unittest.TestCase):
    def test_points_after_delivery(self):
        app = fresh_app(self)
        order = app.orders.place_order(1, 2, [(4, 2)])
        for step in (app.orders.accept, app.orders.mark_ready, app.orders.mark_picked_up, app.orders.mark_delivered):
            step(order.id)
        self.assertIn("points", app.sms.outbox[-1][2])


if __name__ == "__main__":
    unittest.main()
