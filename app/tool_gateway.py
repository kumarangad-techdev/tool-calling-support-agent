from typing import Any

from app.config import Settings
from app.mcp_client import MCPToolGateway
from app.tools import openai_tools


class ToolGateway:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.mcp = MCPToolGateway(settings) if settings.USE_MCP else None

    def openai_tools(self) -> list[dict[str, Any]]:
        if self.mcp:
            return self.mcp.openai_tools()
        return openai_tools()

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if self.mcp:
            return self.mcp.call_tool(name, arguments)
        return {}
