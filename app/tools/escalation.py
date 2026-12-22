from app.schemas import EscalationArgs
from app.tools import register


@register("escalate_to_human", EscalationArgs)
def escalate_to_human(reason: str, summary: str, connection: object) -> dict:
    cursor = connection.execute(
        "INSERT INTO handoffs(reason, summary) VALUES (?, ?)", (reason, summary)
    )
    connection.commit()
    return {"ok": True, "handoff_id": cursor.lastrowid}
