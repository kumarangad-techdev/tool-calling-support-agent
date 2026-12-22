from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

TOOL_REGISTRY: dict[str, tuple[Callable[..., Any], type[BaseModel]]] = {}


def register(
    name: str, argument_model: type[BaseModel]
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(function: Callable[..., Any]) -> Callable[..., Any]:
        TOOL_REGISTRY[name] = (function, argument_model)
        return function

    return decorator


def openai_tools() -> list[dict[str, Any]]:
    tools = []
    for name, (_, model) in TOOL_REGISTRY.items():
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": (model.__doc__ or name),
                    "parameters": model.model_json_schema(),
                },
            }
        )
    return tools
