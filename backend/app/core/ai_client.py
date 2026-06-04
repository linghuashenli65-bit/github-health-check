"""OpenAI-compatible LLM client for AI review features."""

import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


async def chat_completion(
    messages: list[dict[str, str]],
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
    response_format: dict | None = None,
) -> str | None:
    """Call an OpenAI-compatible chat completion API.

    Args:
        messages: List of {"role": ..., "content": ...} messages.
        model: Model name, defaults to settings.ai_model.
        temperature: Sampling temperature.
        max_tokens: Maximum tokens in response.
        response_format: Optional {"type": "json_object"} for structured output.

    Returns:
        The response text content, or None if the call failed.
    """
    api_key = settings.ai_api_key
    if not api_key:
        logger.warning("AI_API_KEY not configured, skipping LLM call")
        return None

    base_url = settings.ai_api_base.rstrip("/")
    model_name = model or settings.ai_model

    body: dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if response_format:
        body["response_format"] = response_format

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{base_url}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        logger.exception("LLM API call failed: %s", e)
        return None
