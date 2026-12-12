"""Shared plumbing for the repositories."""
from delivery.db.connection import Database
from delivery.domain.errors import NotFound


class Repository:
    table = ""

    def __init__(self, db: Database):
        self.db = db

    def _one(self, sql: str, params=(), what: str = "row"):
        row = self.db.query_one(sql, params)
        if row is None:
            raise NotFound(f"{what} not found")
        return row

    def exists(self, row_id: int) -> bool:
        return self.db.query_one(f"SELECT 1 FROM {self.table} WHERE id = ?", (row_id,)) is not None
