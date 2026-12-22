import os
import sqlite3
from typing import Any

from mcp.server.fastmcp import FastMCP
from pydantic import ValidationError

from app.db import initialize
from app.schemas import (
    EscalationArgs,
    FAQArgs,
    OrderStatusArgs,
    RefundArgs,
    TicketArgs,
)
from app.tools.escalation import escalate_to_human as escalate_to_human_tool
from app.tools.faq import search_faq as search_faq_tool
from app.tools.orders import get_order_status as get_order_status_tool
from app.tools.refunds import initiate_refund as initiate_refund_tool
from app.tools.tickets import create_ticket as create_ticket_tool


def _customer_id() -> str:
    customer_id = os.getenv("MCP_CUSTOMER_ID", "").strip()
    if not customer_id:
        raise RuntimeError("MCP_CUSTOMER_ID is required")
    return customer_id


def _db_path() -> str:
    return os.getenv("MCP_DB_PATH", "supportops.db")


def _structured_error(error: Exception) -> dict[str, Any]:
    if isinstance(error, ValidationError):
        return {"ok": False, "error_code": "INVALID_ARGUMENTS", "message": "Invalid arguments"}
    if isinstance(error, RuntimeError):
        return {"ok": False, "error_code": "SERVER_CONFIGURATION", "message": str(error)}
    return {"ok": False, "error_code": "TOOL_ERROR", "message": "Tool execution failed"}


supportops_mcp = FastMCP(
    "SupportOps",
    instructions="SupportOps customer tools. Client-provided customer_id is rejected.",
)
mcp = supportops_mcp


@supportops_mcp.tool()
def get_order_status(order_id: str) -> dict[str, Any]:
    try:
        args = OrderStatusArgs(order_id=order_id)
        connection = initialize(_db_path())
        try:
            return get_order_status_tool(args.order_id, _customer_id(), connection)
        finally:
            connection.close()
    except (ValidationError, RuntimeError, sqlite3.Error, OSError) as error:
        return _structured_error(error)


@supportops_mcp.tool()
def search_faq(query: str) -> dict[str, Any]:
    try:
        args = FAQArgs(query=query)
        return search_faq_tool(args.query)
    except (ValidationError, RuntimeError, OSError) as error:
        return _structured_error(error)


@supportops_mcp.tool()
def create_ticket(issue: str, priority: str) -> dict[str, Any]:
    try:
        args = TicketArgs(issue=issue, priority=priority)
        connection = initialize(_db_path())
        try:
            return create_ticket_tool(args.issue, args.priority, connection)
        finally:
            connection.close()
    except (ValidationError, RuntimeError, sqlite3.Error, OSError) as error:
        return _structured_error(error)


@supportops_mcp.tool()
def initiate_refund(order_id: str, amount: float, reason: str) -> dict[str, Any]:
    try:
        args = RefundArgs(order_id=order_id, amount=amount, reason=reason)
        connection = initialize(_db_path())
        try:
            return initiate_refund_tool(
                args.order_id,
                args.amount,
                args.reason,
                _customer_id(),
                connection,
            )
        finally:
            connection.close()
    except (ValidationError, RuntimeError, sqlite3.Error, OSError) as error:
        return _structured_error(error)


@supportops_mcp.tool()
def escalate_to_human(reason: str, summary: str) -> dict[str, Any]:
    try:
        args = EscalationArgs(reason=reason, summary=summary)
        connection = initialize(_db_path())
        try:
            return escalate_to_human_tool(args.reason, args.summary, connection)
        finally:
            connection.close()
    except (ValidationError, RuntimeError, sqlite3.Error, OSError) as error:
        return _structured_error(error)


http_app = supportops_mcp.streamable_http_app()


if __name__ == "__main__":
    supportops_mcp.run(transport=os.getenv("MCP_TRANSPORT", "stdio"))
