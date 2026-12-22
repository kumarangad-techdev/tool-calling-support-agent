import hashlib
import sqlite3

from app.config import get_settings
from app.guardrails import refund_decision
from app.schemas import RefundArgs
from app.tools import register


def refund_request_key(customer_id: str, order_id: str, amount: float, reason: str) -> str:
    payload = f"{customer_id}|{order_id}|{amount:.2f}|{reason.strip()}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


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
    request_key = refund_request_key(customer_id, order_id, amount, reason)
    if connection.execute("SELECT 1 FROM refunds WHERE request_key = ?", (request_key,)).fetchone():
        return {"ok": True, "status": "already_processed", "reason_code": "IDEMPOTENT_REFUND"}
    if connection.execute(
        "SELECT 1 FROM approvals WHERE request_key = ?", (request_key,)
    ).fetchone():
        return {
            "ok": True,
            "status": "pending_human_approval",
            "reason_code": "IDEMPOTENT_REFUND",
        }
    order = {
        "total": row["total"],
        "delivered": row["delivered"],
        "refunded_amount": row["refunded_amount"],
    }
    decision, reason_code = refund_decision(order, amount, get_settings().REFUND_AUTO_LIMIT)
    if decision == "denied":
        return {"ok": False, "error_code": reason_code, "message": "Refund cannot be initiated"}
    if decision == "pending_human_approval":
        try:
            connection.execute(
                "INSERT INTO approvals(order_id, amount, reason, request_key) "
                "VALUES (?, ?, ?, ?)",
                (order_id, amount, reason, request_key),
            )
            connection.commit()
        except sqlite3.IntegrityError:
            connection.rollback()
            return {
                "ok": True,
                "status": "pending_human_approval",
                "reason_code": "IDEMPOTENT_REFUND",
            }
        return {"ok": True, "status": decision, "reason_code": reason_code}
    try:
        cursor = connection.execute(
            "INSERT INTO refunds(order_id, amount, reason, status, request_key) "
            "VALUES (?, ?, ?, 'approved', ?)",
            (order_id, amount, reason, request_key),
        )
        connection.execute(
            "UPDATE orders SET refunded_amount = refunded_amount + ? WHERE id = ?",
            (amount, order_id),
        )
        connection.commit()
    except sqlite3.IntegrityError:
        connection.rollback()
        return {"ok": True, "status": "already_processed", "reason_code": "IDEMPOTENT_REFUND"}
    return {
        "ok": True,
        "status": decision,
        "refund_id": cursor.lastrowid,
        "reason_code": reason_code,
    }
