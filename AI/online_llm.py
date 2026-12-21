"""Online LLM client using an OpenAI-compatible chat completions API."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional


class OnlineLLM:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 30,
    ) -> None:
        self.base_url = (
            base_url
            or os.getenv("ULTRON_ONLINE_BASE_URL")
            or ""
        ).strip().rstrip("/")

        self.api_key = (
            api_key
            or os.getenv("ULTRON_ONLINE_API_KEY")
            or os.getenv("ULTRON_CLOUD_API_KEY")
            or ""
        ).strip()

        self.model = (
            model
            or os.getenv("ULTRON_ONLINE_MODEL")
            or os.getenv("ULTRON_CLOUD_MODEL")
            or ""
        ).strip()

        self.timeout = max(1, int(timeout))

    def is_configured(self) -> bool:
        return bool(self.base_url and self.api_key and self.model)

    def _endpoint(self) -> str:
        if not self.base_url:
            raise RuntimeError("Online API base URL is not configured.")

        if self.base_url.endswith("/chat/completions"):
            return self.base_url

        if self.base_url.endswith("/v1"):
            return self.base_url + "/chat/completions"

        return self.base_url + "/v1/chat/completions"

    @staticmethod
    def _validate_messages(messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        if not isinstance(messages, list) or not messages:
            raise ValueError("At least one chat message is required.")

        clean_messages = []

        for item in messages:
            if not isinstance(item, dict):
                raise ValueError("Each message must be a dictionary.")

            role = str(item.get("role", "")).strip()
            content = str(item.get("content", ""))

            if role not in {"system", "user", "assistant"}:
                raise ValueError(f"Unsupported message role: {role}")

            if not content.strip():
                continue

            clean_messages.append({
                "role": role,
                "content": content,
            })

        if not clean_messages:
            raise ValueError("No valid messages were supplied.")

        return clean_messages

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        if not self.is_configured():
            raise RuntimeError(
                "Online LLM is not configured. Set the API URL, key, and model."
            )

        safe_messages = self._validate_messages(messages)

        payload = {
            "model": self.model,
            "messages": safe_messages,
            "temperature": max(0.0, min(float(temperature), 2.0)),
            "max_tokens": max(1, int(max_tokens)),
        }

        request = urllib.request.Request(
            self._endpoint(),
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout,
            ) as response:
                result = json.loads(response.read().decode("utf-8"))

        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(
                f"Online API returned HTTP {exc.code}: {detail}"
            ) from exc

        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"Could not connect to online AI service: {exc.reason}"
            ) from exc

        except (TimeoutError, OSError) as exc:
            raise RuntimeError(f"Online AI request failed: {exc}") from exc

        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(
                "The online AI service returned an unexpected response."
            ) from exc

        if isinstance(content, list):
            content = "".join(
                str(part.get("text", ""))
                for part in content
                if isinstance(part, dict)
            )

        text = str(content).strip()

        if not text:
            raise RuntimeError("The online AI returned an empty response.")

        return text
