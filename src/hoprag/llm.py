"""Ollama access.

Every LLM call goes through here so the model is swappable in one place --
Phase 2 benchmarks several models for JSON schema adherence, and that
comparison is only cheap if nothing else hardcodes a model name.
"""

from __future__ import annotations

import urllib.error
import urllib.request
from functools import lru_cache

from langchain_ollama import ChatOllama

from .config import get_settings


@lru_cache
def get_chat_model(temperature: float = 0.0) -> ChatOllama:
    """Temperature 0 by default: extraction and evaluation must be repeatable.

    A non-deterministic eval score cannot back a resume number.
    """
    s = get_settings()
    return ChatOllama(
        model=s.ollama_model,
        base_url=s.ollama_base_url,
        temperature=temperature,
    )


def ollama_is_up() -> bool:
    s = get_settings()
    try:
        with urllib.request.urlopen(f"{s.ollama_base_url}/api/version", timeout=5):
            return True
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def available_models() -> list[str]:
    import json

    s = get_settings()
    try:
        with urllib.request.urlopen(f"{s.ollama_base_url}/api/tags", timeout=5) as r:
            data = json.load(r)
        return [m["name"] for m in data.get("models", [])]
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return []
