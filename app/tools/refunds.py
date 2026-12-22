from app.config import get_settings
from app.guardrails import refund_decision
from app.schemas import RefundArgs
from app.tools import register


@register("initiate_refund", RefundArgs)
def initiate_refund(
    order_id: str,
    amount: float,
    reason: str,
    customer_id: str,
    connection: object,
) -> dict:
    row = connection.execute(
        "SELECT * FROM orders WHERE id = ? AND customer_id = ?", (order_id, customer_id)
    ).fetchone()
    if row is None:
        return {"ok": False, "error_code": "UNAUTHORIZED_ORDER", "message": "Order not found"}
    order = {
        "total": row["total"],
        "delivered": row["delivered"],
        "refunded_amount": row["refunded_amount"],
    }
    decision, reason_code = refund_decision(order, amount, get_settings().REFUND_AUTO_LIMIT)
    if decision == "denied":
        return {"ok": False, "error_code": reason_code, "message": "Refund cannot be initiated"}
    if decision == "pending_human_approval":
        connection.execute(
            "INSERT INTO approvals(order_id, amount, reason) VALUES (?, ?, ?)",
            (order_id, amount, reason),
        )
        connection.commit()
        return {"ok": True, "status": decision, "reason_code": reason_code}
    cursor = connection.execute(
        "INSERT INTO refunds(order_id, amount, reason, status) VALUES (?, ?, ?, 'approved')",
        (order_id, amount, reason),
    )
    connection.execute(
        "UPDATE orders SET refunded_amount = refunded_amount + ? WHERE id = ?",
        (amount, order_id),
    )
    connection.commit()
    return {
        "ok": True,
        "status": decision,
        "refund_id": cursor.lastrowid,
        "reason_code": reason_code,
    }
