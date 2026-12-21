"""Selects the online or offline AI engine."""

from __future__ import annotations

import os
import urllib.error
from typing import Any, Dict, List, Optional

from AI.gemini_llm import GeminiLLM
from AI.online_llm import OnlineLLM
from AI.offline_llm import OfflineLLM


class AIRouter:
    VALID_MODES = {"ONLINE", "OFFLINE"}

    def __init__(
        self,
        online_client: Optional[OnlineLLM] = None,
        offline_client: Optional[OfflineLLM] = None,
        mode: Optional[str] = None,
        connectivity_check=None,
    ) -> None:
        if mode is not None:
            raise ValueError(
                f"Manual mode selection is disabled (requested '{mode}'); "
                "mode follows internet connectivity."
            )

        if online_client is not None:
            self.online = online_client
        else:
            provider = (os.getenv("ULTRON_CLOUD_PROVIDER") or "").strip().lower()
            if provider == "gemini" or (
                os.getenv("GEMINI_API_KEY") and not os.getenv("ULTRON_ONLINE_BASE_URL")
            ):
                self.online = GeminiLLM()
            else:
                self.online = OnlineLLM()
        self.offline = offline_client or OfflineLLM()
        self._connectivity_check = connectivity_check
        self.mode = self._mode_from_connectivity()
        self.last_provider = "none"

    def _ensure_connectivity_check(self) -> None:
        if self._connectivity_check is None:
            from CONNECTIVITY.internet_detector import InternetDetector
            self._connectivity_check = InternetDetector().check

    def _mode_from_connectivity(self) -> str:
        self._ensure_connectivity_check()
        try:
            connected = bool(self._connectivity_check())
        except (urllib.error.URLError, TimeoutError, OSError):
            connected = False
        return "ONLINE" if connected else "OFFLINE"

    def set_mode(self, mode: str) -> None:
        raise ValueError(
            f"Manual mode selection is disabled (requested '{mode}'); "
            "mode follows internet connectivity."
        )

    @staticmethod
    def _is_network_failure(error: Exception) -> bool:
        cause = error
        while cause is not None:
            if isinstance(cause, urllib.error.HTTPError):
                return False
            if isinstance(
                cause,
                (urllib.error.URLError, TimeoutError, OSError),
            ):
                return True
            cause = cause.__cause__
        return False

    def _record_success(self, result: Any, provider: str) -> str:
        if not isinstance(result, str) or not result.strip():
            raise RuntimeError(
                f"{provider.capitalize()} AI returned an empty or invalid response."
            )

        self.last_provider = provider
        return result

    def get_status(self) -> Dict[str, Any]:
        offline_status = self.offline.get_status()
        return {
            "mode": self.mode,
            "online_configured": self.online.is_configured(),
            "offline_available": offline_status["operational"],
            "offline_model_file_found": offline_status["model_file_found"],
            "offline_runtime_installed": offline_status["runtime_installed"],
            "offline_model_loaded": offline_status["model_loaded"],
            "offline_operational": offline_status["operational"],
            "last_provider": self.last_provider,
        }

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        self.last_provider = "none"
        self.mode = self._mode_from_connectivity()

        if self.mode == "ONLINE":
            if not self.online.is_configured():
                raise RuntimeError("ONLINE mode selected, but online AI is not configured.")

            try:
                result = self.online.generate(
                    messages,
                    temperature,
                    max_tokens,
                )
            except Exception as exc:
                if self._is_network_failure(exc):
                    self.mode = "OFFLINE"
                raise

            return self._record_success(result, "online")

        if self.mode == "OFFLINE":
            if not self.offline.is_available():
                raise RuntimeError("OFFLINE mode selected, but no local model is available.")

            result = self.offline.generate(messages, temperature, max_tokens)
            return self._record_success(result, "offline")

        raise RuntimeError(
            f"Invalid internal operating mode '{self.mode}'."
        )
