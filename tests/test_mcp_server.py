import asyncio
import json
import os

from app.db import initialize
from mcp_server import supportops_mcp


def direct_tool_result(name: str, arguments: dict) -> dict:
    result = asyncio.run(supportops_mcp.call_tool(name, arguments))
    if isinstance(result, tuple):
        structured = result[1]
        if isinstance(structured, dict):
            return structured
        content = result[0]
        if content:
            return json.loads(content[0].text)
    if isinstance(result, dict):
        return result
    raise AssertionError("Unexpected MCP direct-call result")


def test_mcp_exposes_only_five_tools():
    tools = asyncio.run(supportops_mcp.list_tools())
    assert {tool.name for tool in tools} == {
        "get_order_status",
        "search_faq",
        "create_ticket",
        "initiate_refund",
        "escalate_to_human",
    }


def test_mcp_order_is_server_customer_scoped(tmp_path):
    db_path = tmp_path / "mcp.db"
    connection = initialize(str(db_path))
    connection.execute("INSERT INTO customers(id, name) VALUES ('cust-a', 'A')")
    connection.execute(
        "INSERT INTO orders(id, customer_id, status, total, delivered, refunded_amount)"
        " VALUES ('ORD-1', 'cust-a', 'delivered', 100, 1, 0)"
    )
    connection.commit()
    connection.close()
    os.environ["MCP_DB_PATH"] = str(db_path)
    os.environ["MCP_CUSTOMER_ID"] = "cust-a"

    result = direct_tool_result("get_order_status", {"order_id": "ORD-1"})
    assert result["ok"] is True


def test_mcp_rejects_customer_id_argument(tmp_path):
    os.environ["MCP_DB_PATH"] = str(tmp_path / "mcp.db")
    os.environ["MCP_CUSTOMER_ID"] = "cust-a"
    result = direct_tool_result(
        "get_order_status",
        {"order_id": "ORD-1", "customer_id": "cust-b"},
    )
    assert result["ok"] is False
    assert result["error_code"] in {"ORDER_NOT_FOUND", "INVALID_ARGUMENTS"}
