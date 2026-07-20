"""OpenAI-compatible LLM client wrapper with graceful failure."""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

from app.config import settings

logger = logging.getLogger("app.ai")

_client: Optional[Any] = None
_client_initialized = False


def _get_client() -> Optional[Any]:
    """Lazily initialize the OpenAI client. Returns None if AI is disabled."""
    global _client, _client_initialized
    if _client_initialized:
        return _client
    _client_initialized = True
    if not settings.llm_enabled or not settings.openai_api_key:
        logger.info("LLM disabled or no API key configured; AI features will use rule-based fallback.")
        return None
    try:
        from openai import OpenAI

        _client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            timeout=30.0,
            max_retries=1,
        )
        logger.info("LLM client initialized against %s", settings.openai_base_url)
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("Failed to initialize LLM client: %s", exc)
        _client = None
    return _client


def _call_model(client, messages: list[dict], *, temperature: float, max_tokens: int):
    """Single model call. Returns (content_str, usage_obj). Raises on failure."""
    resp = client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        response_format={"type": "json_object"},
    )
    content = resp.choices[0].message.content or "{}"
    return content, getattr(resp, "usage", None)


def chat_json(messages: list[dict], *, temperature: float = 0.2, max_tokens: int = 800) -> Optional[dict]:
    """
    Send a chat completion request expecting a JSON object response.
    Returns the parsed dict, or None on any failure (caller must fall back).
    Retries with temperature=1 if the model rejects the requested temperature.
    """
    client = _get_client()
    if client is None:
        return None
    for temps in (temperature, 1.0):
        try:
            content, usage = _call_model(client, messages, temperature=temps, max_tokens=max_tokens)
            if usage:
                logger.info(
                    "LLM usage prompt=%s completion=%s total=%s",
                    getattr(usage, "prompt_tokens", "?"),
                    getattr(usage, "completion_tokens", "?"),
                    getattr(usage, "total_tokens", "?"),
                )
            return json.loads(content)
        except json.JSONDecodeError as exc:
            logger.warning("LLM returned non-JSON content: %s", exc)
            return None
        except Exception as exc:
            msg = str(exc).lower()
            # Some models only allow temperature=1; retry once at 1.0.
            if temps != 1.0 and ("temperature" in msg or "invalid_request" in msg):
                logger.info("LLM rejected temperature=%s; retrying with temperature=1", temps)
                continue
            logger.warning("LLM request failed: %s", exc)
            return None
    return None


def llm_available() -> bool:
    return _get_client() is not None
