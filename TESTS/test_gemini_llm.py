"""Automated mocked tests for GeminiLLM and AIRouter integration."""

from __future__ import annotations

import os
import urllib.error
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from AI.ai_router import AIRouter
from AI.gemini_llm import GeminiLLM


def _mock_client(text: str = "Hello from ULTRON!", side_effect=None):
    client = MagicMock()
    if side_effect is not None:
        client.models.generate_content.side_effect = side_effect
    else:
        client.models.generate_content.return_value = SimpleNamespace(text=text)
    return client


class _FakeAPIError(Exception):
    def __init__(self, code: int, message: str = "API error"):
        super().__init__(message)
        self.code = code


def test_init_defaults():
    with patch.dict(os.environ, {}, clear=True):
        llm = GeminiLLM(api_key="test-key")
        assert llm.model == "gemini-3.5-flash-lite"
        assert llm.is_configured() is True


def test_api_key_missing():
    with patch.dict(os.environ, {}, clear=True):
        llm = GeminiLLM()
        assert llm.is_configured() is False
        with pytest.raises(RuntimeError, match="not configured"):
            llm.generate([{"role": "user", "content": "hi"}])


def test_api_key_present_via_env():
    with patch.dict(os.environ, {"GEMINI_API_KEY": "env-secret-key"}, clear=True):
        llm = GeminiLLM()
        assert llm.is_configured() is True
        assert llm.api_key == "env-secret-key"


def test_english_response():
    client = _mock_client("Good evening. ULTRON online.")
    llm = GeminiLLM(api_key="test-key", client=client)
    reply = llm.generate([{"role": "user", "content": "Hello ULTRON"}])
    assert reply == "Good evening. ULTRON online."


def test_hindi_response():
    client = _mock_client("नमस्ते! मैं ULTRON हूँ।")
    llm = GeminiLLM(api_key="test-key", client=client)
    reply = llm.generate([{"role": "user", "content": "नमस्ते ULTRON"}])
    assert reply == "नमस्ते! मैं ULTRON हूँ।"


def test_system_instruction_handling():
    client = _mock_client("Ready.")
    llm = GeminiLLM(api_key="test-key", client=client)
    llm.generate(
        [
            {"role": "system", "content": "You are ULTRON."},
            {"role": "user", "content": "Status?"},
        ]
    )
    call_kwargs = client.models.generate_content.call_args.kwargs
    assert call_kwargs["model"] == "gemini-3.5-flash-lite"
    assert call_kwargs["contents"] == [{"role": "user", "parts": [{"text": "Status?"}]}]
    cfg = call_kwargs["config"]
    sys_inst = getattr(cfg, "system_instruction", None) or cfg.get("system_instruction")
    assert sys_inst == "You are ULTRON."


def test_multi_turn_conversation():
    client = _mock_client("Your name is Saumya.")
    llm = GeminiLLM(api_key="test-key", client=client)
    reply = llm.generate(
        [
            {"role": "user", "content": "My name is Saumya."},
            {"role": "assistant", "content": "Noted."},
            {"role": "user", "content": "What is my name?"},
        ]
    )
    assert reply == "Your name is Saumya."
    contents = client.models.generate_content.call_args.kwargs["contents"]
    assert [c["role"] for c in contents] == ["user", "model", "user"]


def test_empty_response():
    client = _mock_client("   ")
    llm = GeminiLLM(api_key="test-key", client=client)
    with pytest.raises(RuntimeError, match="empty response"):
        llm.generate([{"role": "user", "content": "Hi"}])


def test_invalid_api_key():
    client = _mock_client(side_effect=_FakeAPIError(401, "Unauthorized"))
    llm = GeminiLLM(api_key="bad-key", client=client)
    with pytest.raises(RuntimeError, match="authentication failed"):
        llm.generate([{"role": "user", "content": "Hi"}])


def test_rate_limit():
    client = _mock_client(side_effect=_FakeAPIError(429, "Quota exceeded"))
    llm = GeminiLLM(api_key="test-key", client=client)
    with pytest.raises(RuntimeError, match="rate limit"):
        llm.generate([{"role": "user", "content": "Hi"}])


def test_server_error():
    client = _mock_client(side_effect=_FakeAPIError(503, "Service unavailable"))
    llm = GeminiLLM(api_key="test-key", client=client)
    with pytest.raises(RuntimeError, match="server error"):
        llm.generate([{"role": "user", "content": "Hi"}])


def test_network_failure():
    client = _mock_client(side_effect=urllib.error.URLError("DNS lookup failed"))
    llm = GeminiLLM(api_key="test-key", client=client)
    with pytest.raises(RuntimeError, match="Could not connect"):
        llm.generate([{"role": "user", "content": "Hi"}])


def test_api_key_redaction():
    secret = "AIzaSySecretKey123456"
    client = _mock_client(side_effect=RuntimeError(f"Request failed with key={secret}"))
    llm = GeminiLLM(api_key=secret, client=client)
    with pytest.raises(RuntimeError) as exc_info:
        llm.generate([{"role": "user", "content": "Hi"}])
    assert secret not in str(exc_info.value)
    assert "[REDACTED]" in str(exc_info.value)


def test_ai_router_uses_gemini_online_and_falls_back_offline():
    client = _mock_client("Online Gemini reply")
    gemini = GeminiLLM(api_key="test-key", client=client)
    router = AIRouter(online_client=gemini, connectivity_check=lambda: True)
    assert router.mode == "ONLINE"
    assert router.generate([{"role": "user", "content": "Hello"}]) == "Online Gemini reply"
    assert router.last_provider == "online"

    # Network failure flips router to OFFLINE
    client.models.generate_content.side_effect = TimeoutError("timed out")
    with pytest.raises(RuntimeError):
        router.generate([{"role": "user", "content": "Hello"}])
    assert router.mode == "OFFLINE"
