from app.schemas import OrderStatusArgs
from app.tools import register


@register("get_order_status", OrderStatusArgs)
def get_order_status(order_id: str, customer_id: str, connection: object) -> dict:
    row = connection.execute(
        "SELECT * FROM orders WHERE id = ? AND customer_id = ?", (order_id, customer_id)
    ).fetchone()
    if row is None:
        return {"ok": False, "error_code": "ORDER_NOT_FOUND", "message": "Order not found"}
    return {"ok": True, "order_id": row["id"], "status": row["status"], "total": row["total"]}
