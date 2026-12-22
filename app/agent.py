import json
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from pydantic import ValidationError

from app.llm import chat
from app.tools import TOOL_REGISTRY


def run_mcp_parallel(tool_calls: list[Any], gateway: object) -> list[dict]:
    def execute(call: Any) -> dict:
        try:
            arguments = json.loads(call.function.arguments)
        except json.JSONDecodeError:
            return {"ok": False, "error_code": "INVALID_ARGUMENTS", "message": "Invalid JSON"}
        return gateway.call_tool(call.function.name, arguments)

    with ThreadPoolExecutor(max_workers=min(len(tool_calls), 4)) as executor:
        return list(executor.map(execute, tool_calls))


def run_tool(name: str, arguments: dict[str, Any], customer_id: str, connection: object) -> dict:
    if name not in TOOL_REGISTRY:
        return {"ok": False, "error_code": "UNKNOWN_TOOL", "message": "Unknown tool"}
    function, model = TOOL_REGISTRY[name]
    try:
        parsed = model.model_validate(arguments)
    except ValidationError as exc:
        return {"ok": False, "error_code": "INVALID_ARGUMENTS", "message": str(exc)}
    kwargs = parsed.model_dump()
    if name in {"get_order_status", "initiate_refund"}:
        kwargs["customer_id"] = customer_id
    if name in {"get_order_status", "create_ticket", "initiate_refund", "escalate_to_human"}:
        kwargs["connection"] = connection
    return function(**kwargs)


def run_parallel(tool_calls: list[Any], customer_id: str, connection: object) -> list[dict]:
    def execute(call: Any) -> dict:
        try:
            arguments = json.loads(call.function.arguments)
        except json.JSONDecodeError:
            return {"ok": False, "error_code": "INVALID_ARGUMENTS", "message": "Invalid JSON"}
        return run_tool(call.function.name, arguments, customer_id, connection)

    with ThreadPoolExecutor(max_workers=min(len(tool_calls), 4)) as executor:
        return list(executor.map(execute, tool_calls))


def agent_loop(
    client: object,
    settings: object,
    messages: list[Any],
    customer_id: str,
    connection: object,
    gateway: object,
) -> tuple[str, list[str], bool]:
    tools_called: list[str] = []
    escalated = False
    for _ in range(settings.MAX_STEPS):
        response = chat(
            client,
            settings,
            messages,
            tools=gateway.openai_tools(),
        )
        assistant = response.choices[0].message
        messages.append(assistant)
        tool_calls = getattr(assistant, "tool_calls", None)
        if not tool_calls:
            return assistant.content or "", tools_called, escalated
        if len(tool_calls) > settings.MAX_TOOL_CALLS_PER_TURN:
            tool_calls = tool_calls[: settings.MAX_TOOL_CALLS_PER_TURN]
        if settings.USE_MCP:
            results = run_mcp_parallel(tool_calls, gateway)
        else:
            results = run_parallel(tool_calls, customer_id, connection)
        for call, result in zip(tool_calls, results):
            tools_called.append(call.function.name)
            if call.function.name == "escalate_to_human":
                escalated = True
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result),
                }
            )
    return (
        "I could not complete this request safely. I am escalating it to a human.",
        tools_called,
        True,
    )
