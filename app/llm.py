import logging
from typing import Any

from openai import OpenAI
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

from app.config import Settings

logger = logging.getLogger(__name__)


def create_client(settings: Settings) -> OpenAI:
    return OpenAI(
        api_key=settings.GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        timeout=settings.gemini_timeout_seconds,
    )


@retry(
    reraise=True,
    stop=stop_after_attempt(5),
    wait=wait_exponential_jitter(initial=1, max=30),
    retry=retry_if_exception_type((TimeoutError, ConnectionError)),
)
def chat(
    client: OpenAI, settings: Settings, messages: list[Any], tools: list[dict] | None = None
) -> Any:
    kwargs: dict[str, Any] = {
        "model": settings.GEMINI_MODEL,
        "messages": messages,
        "temperature": settings.GEMINI_TEMPERATURE,
        "max_tokens": settings.GEMINI_MAX_OUTPUT_TOKENS,
    }
    if tools:
        kwargs["tools"] = tools
    return client.chat.completions.create(**kwargs)
