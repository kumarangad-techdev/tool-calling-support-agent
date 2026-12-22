from app.db import initialize
from app.tools.orders import get_order_status
from app.tools.tickets import create_ticket


def test_order_is_customer_scoped(tmp_path):
    connection = initialize(str(tmp_path / "test.db"))
    connection.execute("INSERT INTO customers(id, name) VALUES ('cust-a', 'A')")
    connection.execute(
        "INSERT INTO orders(id, customer_id, status, total, delivered, refunded_amount)"
        " VALUES ('ORD-1', 'cust-a', 'delivered', 100, 1, 0)"
    )
    connection.commit()
    assert get_order_status("ORD-1", "cust-b", connection)["error_code"] == "ORDER_NOT_FOUND"


def test_create_ticket(tmp_path):
    connection = initialize(str(tmp_path / "test.db"))
    result = create_ticket("Damaged item", "high", connection)
    assert result["ok"] is True
