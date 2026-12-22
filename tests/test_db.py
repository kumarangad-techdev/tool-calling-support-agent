from app.db import initialize


def test_initialize_creates_tables(tmp_path):
    connection = initialize(str(tmp_path / "test.db"))
    tables = {
        row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }
    assert {"customers", "orders", "tickets", "refunds", "approvals", "handoffs"} <= tables
