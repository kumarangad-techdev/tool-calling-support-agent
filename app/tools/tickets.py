from app.schemas import TicketArgs
from app.tools import register


@register("create_ticket", TicketArgs)
def create_ticket(issue: str, priority: str, connection: object) -> dict:
    cursor = connection.execute(
        "INSERT INTO tickets(issue, priority) VALUES (?, ?)", (issue, priority)
    )
    connection.commit()
    return {"ok": True, "ticket_id": cursor.lastrowid}
