import unittest

from tests.helpers import fresh_app


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.routes = fresh_app(self).routes

    def test_place_order_returns_201_and_totals(self):
        status, body = self.routes["POST /orders"]({"customer_id": 1, "restaurant_id": 2,
                                                    "items": [{"item_id": 4, "quantity": 2}]})
        self.assertEqual(status, 201)
        self.assertEqual(body["totals"]["subtotal"]["display"], "$27.00")

    def test_tip_round_trips(self):
        status, body = self.routes["POST /orders"]({"customer_id": 1, "restaurant_id": 2, "tip": "3.50",
                                                    "items": [{"item_id": 4, "quantity": 1}]})
        self.assertEqual(status, 201)
        self.assertEqual(body["totals"]["tip"]["display"], "$3.50")
        status, again = self.routes["GET /orders/{id}"](body["id"])
        self.assertEqual(again["totals"]["total"], body["totals"]["total"])

    def test_missing_field_is_400(self):
        status, body = self.routes["POST /orders"]({"customer_id": 1})
        self.assertEqual(status, 400)
        self.assertIn("restaurant_id", body["error"])

    def test_unknown_order_is_404(self):
        status, _ = self.routes["GET /orders/{id}"](999)
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
