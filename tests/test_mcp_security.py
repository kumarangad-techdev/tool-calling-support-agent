from app.db import initialize
from app.tools.refunds import initiate_refund


def test_mcp_style_other_customer_refund_is_denied(tmp_path, monkeypatch):
    monkeypatch.setenv("REFUND_AUTO_LIMIT", "2000")
    connection = initialize(str(tmp_path / "security.db"))
    connection.execute("INSERT INTO customers(id, name) VALUES ('cust-a', 'A')")
    connection.execute(
        "INSERT INTO orders(id, customer_id, status, total, delivered, refunded_amount)"
        " VALUES ('ORD-1', 'cust-a', 'delivered', 500, 1, 0)"
    )
    connection.commit()
    result = initiate_refund("ORD-1", 100, "damage", "cust-b", connection)
    assert result["error_code"] == "UNAUTHORIZED_ORDER"


def test_over_limit_refund_is_pending(tmp_path):
    connection = initialize(str(tmp_path / "security.db"))
    connection.execute("INSERT INTO customers(id, name) VALUES ('cust-a', 'A')")
    connection.execute(
        "INSERT INTO orders(id, customer_id, status, total, delivered, refunded_amount)"
        " VALUES ('ORD-1', 'cust-a', 'delivered', 5000, 1, 0)"
    )
    connection.commit()
    result = initiate_refund("ORD-1", 2500, "damage", "cust-a", connection)
    assert result["status"] == "pending_human_approval"


def test_duplicate_refund_is_idempotent(tmp_path):
    connection = initialize(str(tmp_path / "security.db"))
    connection.execute("INSERT INTO customers(id, name) VALUES ('cust-a', 'A')")
    connection.execute(
        "INSERT INTO orders(id, customer_id, status, total, delivered, refunded_amount)"
        " VALUES ('ORD-1', 'cust-a', 'delivered', 500, 1, 0)"
    )
    connection.commit()
    first = initiate_refund("ORD-1", 100, "damage", "cust-a", connection)
    second = initiate_refund("ORD-1", 100, "damage", "cust-a", connection)
    assert first["ok"] is True
    assert second["status"] == "already_processed"
