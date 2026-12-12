"""A thin wrapper around sqlite3: parameterised queries and a transaction helper."""
import sqlite3
from contextlib import contextmanager


class Database:
    def __init__(self, path: str = ":memory:"):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")

    def execute(self, sql: str, params=()) -> int:
        """Run a write; returns the last inserted row id."""
        cur = self._conn.execute(sql, params)
        self._conn.commit()
        return cur.lastrowid

    def query(self, sql: str, params=()) -> list[sqlite3.Row]:
        return self._conn.execute(sql, params).fetchall()

    def query_one(self, sql: str, params=()):
        return self._conn.execute(sql, params).fetchone()

    @contextmanager
    def transaction(self):
        try:
            yield self._conn
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise

    def close(self) -> None:
        self._conn.close()


_default = None


def get_db(path: str = ":memory:") -> Database:
    """The process-wide database (created on first use)."""
    global _default
    if _default is None:
        _default = Database(path)
    return _default
