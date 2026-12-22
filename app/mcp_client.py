import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

from app.config import Settings


class MCPToolGateway:
    def __init__(self, settings: Settings):
        self.settings = settings

    def openai_tools(self) -> list[dict[str, Any]]:
        return asyncio.run(self._openai_tools_async())

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return asyncio.run(self._call_tool_async(name, arguments))

    async def _openai_tools_async(self) -> list[dict[str, Any]]:
        async def operation(session: ClientSession) -> list[dict[str, Any]]:
            result = await session.list_tools()
            return [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or tool.name,
                        "parameters": tool.inputSchema,
                    },
                }
                for tool in result.tools
                if tool.name
                in {
                    "get_order_status",
                    "search_faq",
                    "create_ticket",
                    "initiate_refund",
                    "escalate_to_human",
                }
            ]

        return await self._with_session(operation)

    async def _call_tool_async(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        async def operation(session: ClientSession) -> dict[str, Any]:
            async with asyncio.timeout(self.settings.MCP_TOOL_TIMEOUT_S):
                result = await session.call_tool(name, arguments)
            for item in result.content:
                if getattr(item, "type", None) == "text":
                    try:
                        return json.loads(item.text)
                    except json.JSONDecodeError:
                        return {
                            "ok": False,
                            "error_code": "INVALID_MCP_RESULT",
                            "message": "Invalid MCP result",
                        }
            return {
                "ok": False,
                "error_code": "MCP_NO_RESULT",
                "message": "MCP tool returned no text",
            }

        return await self._with_session(operation)

    async def _with_session(self, operation):
        if self.settings.MCP_TRANSPORT == "stdio":
            env = os.environ.copy()
            env.update(
                {
                    "MCP_CUSTOMER_ID": self.settings.MCP_CUSTOMER_ID,
                    "MCP_DB_PATH": self.settings.MCP_DB_PATH,
                    "MCP_TRANSPORT": "stdio",
                }
            )
            project_root = Path(__file__).resolve().parent.parent
            server = StdioServerParameters(
                command=sys.executable,
                args=["-m", "mcp_server"],
                cwd=project_root,
                env=env,
            )
            async with (
                stdio_client(server) as (read_stream, write_stream),
                ClientSession(read_stream, write_stream) as session,
            ):
                await session.initialize()
                return await operation(session)

        headers = {}
        if self.settings.MCP_AUTH_TOKEN:
            headers["Authorization"] = f"Bearer {self.settings.MCP_AUTH_TOKEN}"
        async with (
            httpx.AsyncClient(headers=headers, timeout=self.settings.MCP_TOOL_TIMEOUT_S) as http,
            streamable_http_client(self.settings.MCP_SERVER_URL, http_client=http) as (
                read_stream,
                write_stream,
                _,
            ),
            ClientSession(read_stream, write_stream) as session,
        ):
            await session.initialize()
            return await operation(session)
