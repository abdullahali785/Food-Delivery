"""Sample data for local runs and tests."""


def seed(db) -> None:
    db.execute("INSERT INTO customers VALUES (1, 'Maya Chen', '+15550100', 'maya@example.com', '12 Elm St', 41.881, -87.623)")
    db.execute("INSERT INTO customers VALUES (2, 'Omar Haddad', '+15550101', 'omar@example.com', '88 Lake Ave', 41.892, -87.611)")
    db.execute("INSERT INTO restaurants VALUES (1, 'Saffron House', 41.884, -87.631, 1, 20)")
    db.execute("INSERT INTO restaurants VALUES (2, 'Noodle Lab', 41.879, -87.640, 1, 12)")
    db.execute("INSERT INTO restaurants VALUES (3, 'Late Night Tacos', 41.900, -87.650, 0, 10)")
    items = [
        (1, 1, "Chicken Biryani", 1495), (2, 1, "Garlic Naan", 395), (3, 1, "Mango Lassi", 450),
        (4, 2, "Dan Dan Noodles", 1350), (5, 2, "Pork Dumplings", 895), (6, 2, "Cucumber Salad", 550),
        (7, 3, "Al Pastor Taco", 425), (8, 3, "Elote", 500),
    ]
    for item in items:
        db.execute("INSERT INTO menu_items (id, restaurant_id, name, price_cents) VALUES (?, ?, ?, ?)", item)
    db.execute("INSERT INTO couriers VALUES (1, 'Sam Ortiz', '+15550200', 'bike', 41.883, -87.629, 1, NULL)")
    db.execute("INSERT INTO couriers VALUES (2, 'Lena Brooks', '+15550201', 'scooter', 41.870, -87.650, 1, NULL)")
    db.execute("INSERT INTO couriers VALUES (3, 'Ravi Patel', '+15550202', 'car', 41.910, -87.600, 0, NULL)")
