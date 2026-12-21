"""Online LLM client using the official Google Gen AI SDK."""

from __future__ import annotations

import os
import urllib.error
from typing import Any, Dict, List, Optional, Tuple

try:
    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types as genai_types
except ImportError:  # pragma: no cover
    genai = None  # type: ignore[assignment]
    genai_errors = None  # type: ignore[assignment]
    genai_types = None  # type: ignore[assignment]


class GeminiLLM:
    DEFAULT_MODEL = "gemini-3.5-flash-lite"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 30,
        client: Optional[Any] = None,
    ) -> None:
        self.api_key = (
            api_key
            if api_key is not None
            else (os.getenv("GEMINI_API_KEY") or "")
        ).strip()
        self.model = (
            model
            if model is not None
            else (os.getenv("ULTRON_CLOUD_MODEL") or self.DEFAULT_MODEL)
        ).strip()
        self.timeout = max(1, int(timeout))
        self._client = client

    def is_configured(self) -> bool:
        return bool(self.api_key and self.model)

    def _redact(self, text: str) -> str:
        if self.api_key and self.api_key in text:
            return text.replace(self.api_key, "[REDACTED]")
        return text

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        if genai is None:
            raise RuntimeError("google-genai SDK is not installed.")
        self._client = genai.Client(api_key=self.api_key)
        return self._client

    @staticmethod
    def _map_messages(
        messages: List[Dict[str, str]],
    ) -> Tuple[Optional[str], List[Dict[str, Any]]]:
        if not isinstance(messages, list) or not messages:
            raise ValueError("At least one chat message is required.")

        system_parts: List[str] = []
        contents: List[Dict[str, Any]] = []

        for item in messages:
            if not isinstance(item, dict):
                raise ValueError("Each message must be a dictionary.")

            role = str(item.get("role", "")).strip()
            content = str(item.get("content", ""))

            if role not in {"system", "user", "assistant"}:
                raise ValueError(f"Unsupported message role: {role}")

            if not content.strip():
                continue

            if role == "system":
                system_parts.append(content.strip())
            else:
                gemini_role = "model" if role == "assistant" else "user"
                contents.append(
                    {
                        "role": gemini_role,
                        "parts": [{"text": content}],
                    }
                )

        if not contents:
            raise ValueError("No valid conversation messages were supplied.")

        system_instruction = "\n\n".join(system_parts) if system_parts else None
        return system_instruction, contents

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        if not self.is_configured():
            raise RuntimeError(
                "Gemini LLM is not configured. Set GEMINI_API_KEY and model."
            )

        system_instruction, contents = self._map_messages(messages)
        client = self._get_client()

        config_kwargs: Dict[str, Any] = {
            "temperature": max(0.0, min(float(temperature), 2.0)),
            "max_output_tokens": max(1, int(max_tokens)),
        }
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction

        config = (
            genai_types.GenerateContentConfig(**config_kwargs)
            if genai_types is not None
            else config_kwargs
        )

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=contents,
                config=config,
            )
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise RuntimeError(
                self._redact(f"Could not connect to Gemini API: {exc}")
            ) from exc
        except Exception as exc:
            code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
            msg = self._redact(str(exc))
            if code in (401, 403):
                raise RuntimeError(
                    f"Gemini API authentication failed (HTTP {code})."
                ) from exc
            if code == 429:
                raise RuntimeError(
                    "Gemini API rate limit exceeded (HTTP 429)."
                ) from exc
            if isinstance(code, int) and 500 <= code < 600:
                raise RuntimeError(
                    f"Gemini API server error (HTTP {code})."
                ) from exc
            if code in (400, 404):
                raise RuntimeError(
                    f"Gemini API request/model error (HTTP {code}): {msg}"
                ) from exc
            raise RuntimeError(f"Gemini API request failed: {msg}") from exc

        text = str(getattr(response, "text", "") or "").strip()
        if not text:
            raise RuntimeError("Gemini API returned an empty response.")

        return text
