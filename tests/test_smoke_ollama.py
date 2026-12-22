"""Phase 0 acceptance: Ollama returns a completion through our wrapper."""

import pytest

from hoprag.config import get_settings
from hoprag.llm import available_models, get_chat_model, ollama_is_up

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module", autouse=True)
def _require_ollama():
    if not ollama_is_up():
        pytest.skip("Ollama unreachable -- run `brew services start ollama`")


def test_configured_model_is_pulled():
    s = get_settings()
    models = available_models()
    assert s.ollama_model in models, f"{s.ollama_model} not pulled; have {models}"


def test_completion_round_trip():
    reply = get_chat_model().invoke("Reply with exactly one word: ping")
    assert isinstance(reply.content, str)
    assert reply.content.strip(), "model returned empty content"
