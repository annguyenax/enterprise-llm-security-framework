"""Offline unit tests for DeepSeekLLMProvider (ADR-004, no network calls)."""
from __future__ import annotations

import io
import json
from unittest.mock import patch
from urllib.error import HTTPError

import pytest

from app.schemas.requests import RAGContextChunk
from app.services.llm_provider import LLMProviderRequest
from app.services.providers.deepseek import DeepSeekLLMProvider


class _FakeHTTPResponse:
    def __init__(self, body: dict):
        self._raw = json.dumps(body).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_deepseek_requires_api_key(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="DEEPSEEK_API_KEY"):
        DeepSeekLLMProvider()


def test_deepseek_rejects_non_https_remote_url():
    with pytest.raises(ValueError, match="https"):
        DeepSeekLLMProvider(api_key="test-key-never-logged", base_url="http://api.deepseek.com")


def test_deepseek_payload_parity_and_generate():
    prov = DeepSeekLLMProvider(api_key="sk-fake-secret-999", model_name="deepseek-chat", temperature=0.2)
    req = LLMProviderRequest(
        request_id="req-ds-test-1",
        prompt="Đơn DH-2026-00003 ở trạng thái nào?",
        sanitized_prompt="Đơn DH-2026-00003 ở trạng thái nào?",
        context_chunks=[RAGContextChunk(doc_id="d1", text="Đơn đã giao.", metadata={"filename": "order.txt"})],
        metadata={"role": "member", "department": "CSKH"},
    )
    payload = prov.build_payload(req)
    assert payload["model"] == "deepseek-chat"
    assert payload["temperature"] == 0.2
    assert payload["messages"][0]["role"] == "system"
    assert payload["messages"][1]["role"] == "system"
    assert "[order.txt]" in payload["messages"][1]["content"]
    assert payload["messages"][-1] == {"role": "user", "content": req.sanitized_prompt}

    fake_resp = _FakeHTTPResponse({
        "model": "deepseek-chat",
        "choices": [{"message": {"content": "```json\n{\"final\": \"OK\"}\n```"}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 120, "completion_tokens": 15},
    })
    with patch("app.services.providers.deepseek.urlopen", return_value=fake_resp) as m_open:
        res = prov.generate(req)
        assert res.provider_name == "deepseek"
        assert res.model_name == "deepseek-chat"
        assert res.is_mock is False
        assert '"final": "OK"' in res.text
        assert res.usage == {"input_units": 120, "output_units": 15}
        sent_req = m_open.call_args[0][0]
        assert sent_req.full_url == "https://api.deepseek.com/chat/completions"
        assert sent_req.headers["Authorization"] == "Bearer sk-fake-secret-999"


def test_deepseek_http_error_never_leaks_key():
    prov = DeepSeekLLMProvider(api_key="sk-ultra-secret-xyz", max_retries=0)
    req = LLMProviderRequest(request_id="req-ds-test-2", prompt="hello", sanitized_prompt="hello", context_chunks=[], metadata={})
    err = HTTPError("https://api.deepseek.com/chat/completions", 401, "Unauthorized", {}, io.BytesIO(b"sk-ultra-secret-xyz"))
    with patch("app.services.providers.deepseek.urlopen", side_effect=err):
        with pytest.raises(RuntimeError) as exc_info:
            prov.generate(req)
    assert "HTTP 401" in str(exc_info.value)
    assert "sk-ultra-secret-xyz" not in str(exc_info.value)
