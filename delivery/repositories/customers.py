from delivery.domain.models import Customer
from delivery.repositories.base import Repository


class CustomerRepository(Repository):
    table = "customers"

    @staticmethod
    def _to_customer(row) -> Customer:
        return Customer(row["id"], row["name"], row["phone"], row["email"], row["address"], row["lat"], row["lng"])

    def get(self, customer_id: int) -> Customer:
        return self._to_customer(self._one("SELECT * FROM customers WHERE id = ?", (customer_id,), "customer"))

    def by_phone(self, phone: str) -> Customer:
        return self._to_customer(self._one("SELECT * FROM customers WHERE phone = ?", (phone,), "customer"))

    def add(self, customer: Customer) -> Customer:
        customer.id = self.db.execute(
            "INSERT INTO customers (name, phone, email, address, lat, lng) VALUES (?, ?, ?, ?, ?, ?)",
            (customer.name, customer.phone, customer.email, customer.address, customer.lat, customer.lng),
        )
        return customer
