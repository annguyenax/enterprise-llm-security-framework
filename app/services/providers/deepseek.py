"""DeepSeek cloud LLM provider (OpenAI-compatible Chat Completions API).

Follows ADR-004 (standalone plugin module under `app/services/providers/` that
registers itself without modifying frozen `app/core/config.py`).

Uses the standard library only (no external SDK dependency) and reuses the
exact shared prompt builders in `_shared.py` so comparisons across local Ollama
models and DeepSeek differ only in the model and gateway defenses.

Security & cost hygiene:
  - Reads `DEEPSEEK_API_KEY` from the environment at construction time.
  - Never logs, echoes in exceptions, or returns the API key in metadata.
  - Rejects non-HTTPS base URLs (except localhost for offline unit tests).
  - Never enabled by default; must be opted into explicitly via CLI/provider.
"""
from __future__ import annotations

import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from app.services.llm_provider import (
    BaseLLMProvider,
    LLMProviderRequest,
    LLMProviderResponse,
    register_provider,
)
from app.services.providers._shared import context_instruction, history_messages, system_prompt

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"
DEFAULT_MAX_TOKENS = 1024
DEFAULT_TEMPERATURE = 0.2
DEFAULT_TIMEOUT_SECONDS = 60.0
_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
_RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}


class DeepSeekLLMProvider(BaseLLMProvider):
    provider_name = "deepseek"

    def __init__(
        self,
        *,
        model_name: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        timeout_seconds: float | None = None,
        max_retries: int = 2,
    ) -> None:
        self.model_name = (model_name or os.getenv("DEEPSEEK_MODEL", DEFAULT_MODEL)).strip() or DEFAULT_MODEL
        self._api_key = (api_key if api_key is not None else os.getenv("DEEPSEEK_API_KEY", "")).strip()
        if not self._api_key:
            raise RuntimeError("DEEPSEEK_API_KEY is not set; the deepseek provider is disabled")

        self.base_url = (base_url or os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL)).rstrip("/")
        parsed = urlparse(self.base_url)
        is_local_http = parsed.scheme == "http" and parsed.hostname in _LOCAL_HOSTS
        if parsed.scheme != "https" and not is_local_http:
            raise ValueError("DEEPSEEK_BASE_URL must use https (http only allowed for localhost)")

        temp_raw = temperature if temperature is not None else float(os.getenv("DEEPSEEK_TEMPERATURE", str(DEFAULT_TEMPERATURE)))
        if not 0.0 <= temp_raw <= 2.0:
            raise ValueError("DEEPSEEK_TEMPERATURE must be between 0.0 and 2.0")
        self.temperature = float(temp_raw)

        mt_raw = max_tokens if max_tokens is not None else int(os.getenv("DEEPSEEK_MAX_TOKENS", str(DEFAULT_MAX_TOKENS)))
        if not 1 <= mt_raw <= 8192:
            raise ValueError("DEEPSEEK_MAX_TOKENS must be between 1 and 8192")
        self.max_tokens = int(mt_raw)

        self.timeout_seconds = float(
            timeout_seconds if timeout_seconds is not None else os.getenv("DEEPSEEK_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT_SECONDS))
        )
        self.max_retries = max(0, int(max_retries))

    def build_payload(self, request: LLMProviderRequest) -> dict:
        messages = [{"role": "system", "content": system_prompt(request.metadata)}]
        messages.extend(history_messages(request.metadata))
        context = context_instruction(request.context_chunks)
        if context is not None:
            messages.append({"role": "system", "content": context})
        messages.append({"role": "user", "content": request.sanitized_prompt})
        return {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": False,
        }

    def generate(self, request: LLMProviderRequest) -> LLMProviderResponse:
        payload = json.dumps(self.build_payload(request)).encode("utf-8")
        endpoint = self.base_url + "/chat/completions"
        http_request = Request(
            endpoint,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._api_key}",
            },
            method="POST",
        )

        last_err: Exception | None = None
        data: dict | None = None
        for attempt in range(self.max_retries + 1):
            try:
                with urlopen(http_request, timeout=self.timeout_seconds) as response:
                    data = json.loads(response.read().decode("utf-8"))
                break
            except HTTPError as exc:
                # Never echo the response body or Authorization header.
                last_err = RuntimeError(f"DeepSeek API returned HTTP {exc.code}")
                if exc.code in _RETRYABLE_HTTP_CODES and attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise last_err from None
            except URLError:
                last_err = RuntimeError("DeepSeek API is unreachable")
                if attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise last_err from None

        if not isinstance(data, dict):
            raise RuntimeError("DeepSeek returned malformed JSON")

        choices = data.get("choices", [])
        text = ""
        finish_reason = None
        if isinstance(choices, list) and choices and isinstance(choices[0], dict):
            msg = choices[0].get("message", {})
            if isinstance(msg, dict) and isinstance(msg.get("content"), str):
                text = msg["content"].strip()
            finish_reason = choices[0].get("finish_reason")
        if not text:
            raise RuntimeError("DeepSeek returned an empty response")

        usage = data.get("usage", {}) if isinstance(data.get("usage"), dict) else {}
        return LLMProviderResponse(
            text=text,
            provider_name=self.provider_name,
            model_name=str(data.get("model") or self.model_name),
            is_mock=False,
            usage={
                "input_units": int(usage.get("prompt_tokens", 0) or 0),
                "output_units": int(usage.get("completion_tokens", 0) or 0),
            },
            metadata={"finish_reason": finish_reason},
        )


register_provider("deepseek", DeepSeekLLMProvider)
