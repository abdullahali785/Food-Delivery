from delivery.bootstrap import build_app
from delivery.config import Settings
from delivery.db.connection import Database


def fresh_app(test=None):
    """A new app on its own in-memory database, with the sample data (closed after the test)."""
    db = Database(":memory:")
    if test is not None:
        test.addCleanup(db.close)
    return build_app(Settings(), db=db, with_sample_data=True)
