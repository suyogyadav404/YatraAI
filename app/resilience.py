import asyncio
import json
import time
from typing import Any
from langchain_core.messages import BaseMessage


def _truncate_text(value: Any, max_len: int = 90) -> str:
    if value is None:
        return ""
    text = " ".join(str(value).split())
    return text if len(text) <= max_len else text[: max_len - 1].rstrip() + "…"


def compact_places(items: list[dict[str, Any]], limit: int = 4) -> list[dict[str, Any]]:
    """Keep top N places with only short fields to avoid inflating TPM."""
    compacted: list[dict[str, Any]] = []
    for item in (items or [])[:limit]:
        entry: dict[str, Any] = {
            "name": _truncate_text(item.get("name") or item.get("title"), 55),
        }
        area = item.get("area") or item.get("location") or item.get("vicinity")
        if area:
            entry["area"] = _truncate_text(area, 40)
        price = item.get("price_inr") or item.get("price") or item.get("cost")
        if price is not None and str(price).strip() != "":
            entry["price"] = _truncate_text(price, 25)
        note = item.get("note") or item.get("summary") or item.get("description")
        if note:
            entry["note"] = _truncate_text(note, 80)
        compacted.append(entry)
    return compacted


def compact_weather(weather_data: Any, max_chars: int = 240) -> str:
    """Flatten weather dict/text into a short single-line summary."""
    if isinstance(weather_data, dict):
        parts = [
            f"{k}: {_truncate_text(v, 35)}"
            for k, v in weather_data.items()
            if v is not None and str(v).strip() != ""
        ]
        return _truncate_text(" | ".join(parts), max_chars)
    return _truncate_text(weather_data, max_chars)


def compact_context_block(label: str, payload: Any, max_chars: int = 900) -> str:
    """Serialize node/tool output compactly and cap total character length."""
    if isinstance(payload, str):
        text = " ".join(payload.split())
    else:
        text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    if len(text) > max_chars:
        text = text[: max_chars - 1].rstrip() + "…"
    return f"[{label}] {text}"


def _is_retryable_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return (
        "429" in msg
        or "413" in msg
        or "rate_limit" in msg
        or "tokens per minute" in msg
        or "too large" in msg
    )


def invoke_with_retry(
    llm: Any,
    messages: list[BaseMessage],
    fallback_llm: Any = None,
    max_retries: int = 2,
    base_delay: float = 1.5,
):
    """Retry transient 429/413 rate or payload errors, optionally falling back to a backup LLM."""
    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            return llm.invoke(messages)
        except Exception as exc:
            last_err = exc
            if not _is_retryable_error(exc):
                raise
            if attempt < max_retries:
                time.sleep(base_delay * (attempt + 1))

    if fallback_llm is not None:
        return fallback_llm.invoke(messages)

    assert last_err is not None
    raise last_err


async def ainvoke_with_retry(
    llm: Any,
    messages: list[BaseMessage],
    fallback_llm: Any = None,
    max_retries: int = 2,
    base_delay: float = 1.5,
):
    """Async retry on transient 429/413 rate or payload errors, optionally falling back to a backup LLM."""
    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            return await llm.ainvoke(messages)
        except Exception as exc:
            last_err = exc
            if not _is_retryable_error(exc):
                raise
            if attempt < max_retries:
                await asyncio.sleep(base_delay * (attempt + 1))

    if fallback_llm is not None:
        return await fallback_llm.ainvoke(messages)

    assert last_err is not None
    raise last_err