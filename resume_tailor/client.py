"""Client for configurable OpenAI-compatible endpoints (default Ollama)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


class LLMClientError(RuntimeError):
    """Raised when the LLM endpoint cannot be reached or returns an error."""


class OpenAICompatibleClient:
    """Minimal OpenAI-compatible chat client over the standard library.

    Defaults to Ollama's OpenAI-compatible endpoint at
    http://localhost:11434/v1. No API keys are required by default.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        model: str = "llama3.2",
        timeout: float = 120.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int | None = None,
    ) -> str:
        """Send a chat completion request and return the assistant message text."""
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:  # pragma: no cover - network path
            detail = exc.read().decode("utf-8", errors="replace")
            raise LLMClientError(
                f"LLM endpoint returned HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:  # pragma: no cover - network path
            raise LLMClientError(f"Cannot reach LLM endpoint {self.base_url}: {exc}") from exc

        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            raise LLMClientError(
                f"LLM endpoint returned invalid JSON: {body[:200]!r}"
            ) from exc

        try:
            return parsed["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMClientError(
                f"Unexpected LLM response format: {parsed!r}"
            ) from exc
