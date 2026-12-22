import structlog

logger = structlog.get_logger()


def refund_decision(order: dict, amount: float, auto_limit: float) -> tuple[str, str]:
    if amount <= 0:
        return "denied", "INVALID_AMOUNT"
    if amount > order["total"] - order["refunded_amount"]:
        return "denied", "AMOUNT_EXCEEDS_REMAINING_TOTAL"
    if not order["delivered"]:
        return "denied", "ORDER_NOT_DELIVERED"
    if amount <= auto_limit:
        return "approved", "WITHIN_AUTO_LIMIT"
    return "pending_human_approval", "ABOVE_AUTO_LIMIT"
