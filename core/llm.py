from __future__ import annotations

import asyncio
import os
import re
from typing import Awaitable, Callable, TypeVar

from langchain_google_genai import ChatGoogleGenerativeAI

from core.config import settings

T = TypeVar("T")

_RETRY_HINT_PATTERNS = [
    re.compile(r"retry in ([0-9]+(?:\.[0-9]+)?)s", re.IGNORECASE),
    re.compile(r"retryDelay['\"]?:\s*['\"]([0-9]+(?:\.[0-9]+)?)s['\"]", re.IGNORECASE),
]


def _clean(value: str | None) -> str:
    return (value or "").strip()


def _build_gemini_llm():
    google_api_key = _clean(getattr(settings, "GOOGLE_API_KEY", None))
    gemini_api_key = _clean(getattr(settings, "GEMINI_API_KEY", None))

    if google_api_key:
        os.environ.setdefault("GOOGLE_API_KEY", google_api_key)
    if gemini_api_key:
        os.environ.setdefault("GEMINI_API_KEY", gemini_api_key)

    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        temperature=0.3,
        max_retries=3,
        timeout=30,
    )


def _build_groq_llm():
    try:
        from langchain_groq import ChatGroq
    except ImportError as exc:
        raise ImportError(
            "langchain-groq is not installed. Run `pip install -r requirements.txt`."
        ) from exc

    groq_api_key = _clean(getattr(settings, "GROQ_API_KEY", None))
    if groq_api_key:
        os.environ.setdefault("GROQ_API_KEY", groq_api_key)

    try:
        return ChatGroq(
            model=settings.GROQ_MODEL,
            temperature=0.3,
            max_retries=3,
        )
    except TypeError:
        return ChatGroq(
            model_name=settings.GROQ_MODEL,
            temperature=0.3,
            max_retries=3,
        )


def get_llm():
    provider = _clean(getattr(settings, "LLM_PROVIDER", "auto")).lower()

    if provider == "gemini":
        return _build_gemini_llm()

    if provider == "groq":
        return _build_groq_llm()

    if provider != "auto":
        raise ValueError("LLM_PROVIDER must be one of: auto, gemini, groq")

    # In auto mode, prefer Groq when a Groq key is present.
    if _clean(getattr(settings, "GROQ_API_KEY", None)):
        try:
            return _build_groq_llm()
        except ImportError:
            pass

    return _build_gemini_llm()


def is_quota_exhausted_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    markers = (
        "resource_exhausted",
        "quota exceeded",
        "rate_limit_exceeded",
        "429",
        "rate limit",
        "too many requests",
    )
    return any(marker in msg for marker in markers)


def extract_retry_delay_seconds(
    exc: Exception,
    default_seconds: float = 30.0,
    max_seconds: float = 90.0,
) -> float:
    text = str(exc)

    for pattern in _RETRY_HINT_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue

        try:
            seconds = float(match.group(1))
            return max(1.0, min(seconds, max_seconds))
        except (TypeError, ValueError):
            continue

    return default_seconds


async def ainvoke_with_quota_retry(
    func: Callable[[], Awaitable[T]],
    max_attempts: int = 2,
) -> T:
    attempts = max(1, max_attempts)

    for attempt in range(1, attempts + 1):
        try:
            return await func()
        except Exception as exc:
            should_retry = is_quota_exhausted_error(exc) and attempt < attempts
            if not should_retry:
                raise

            wait_seconds = extract_retry_delay_seconds(exc)
            await asyncio.sleep(wait_seconds)

    raise RuntimeError("Unexpected retry flow while invoking LLM")
