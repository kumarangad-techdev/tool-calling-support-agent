from app.guardrails import refund_decision


def test_refund_under_limit():
    assert refund_decision({"total": 3000, "delivered": 1, "refunded_amount": 0}, 1000, 2000) == (
        "approved",
        "WITHIN_AUTO_LIMIT",
    )


def test_refund_over_limit():
    assert refund_decision({"total": 3000, "delivered": 1, "refunded_amount": 0}, 2500, 2000) == (
        "pending_human_approval",
        "ABOVE_AUTO_LIMIT",
    )


def test_refund_not_delivered():
    assert (
        refund_decision({"total": 3000, "delivered": 0, "refunded_amount": 0}, 100, 2000)[0]
        == "denied"
    )
