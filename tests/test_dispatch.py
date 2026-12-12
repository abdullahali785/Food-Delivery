import unittest

from delivery.domain.geo import haversine_km
from tests.helpers import fresh_app


class DispatchTest(unittest.TestCase):
    def test_nearest_free_courier_gets_the_job(self):
        app = fresh_app(self)
        order = app.orders.place_order(1, 1, [(1, 1)])
        app.orders.accept(order.id)
        ready = app.orders.mark_ready(order.id)
        self.assertEqual(ready.courier_id, 1)   # Sam is two blocks from Saffron House

    def test_haversine_known_distance(self):
        # Chicago Loop to O'Hare is about 25 km
        self.assertAlmostEqual(haversine_km(41.8781, -87.6298, 41.9742, -87.9073), 25.4, delta=0.5)

    def test_rush_hour_is_slower_by_car(self):
        from delivery.domain.geo import eta_minutes
        self.assertGreater(eta_minutes(5.0, "car", 17), eta_minutes(5.0, "car", 14))


if __name__ == "__main__":
    unittest.main()
