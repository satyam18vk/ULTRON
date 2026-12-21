"""Local GGUF model client powered by optional llama-cpp-python."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Dict, List, Optional


class OfflineLLM:
    def __init__(
        self,
        model_path: Optional[str] = None,
        context_size: int = 2048,
        threads: Optional[int] = None,
        gpu_layers: int = 0,
    ) -> None:
        configured_model_path = (
            model_path
            or os.getenv("ULTRON_OFFLINE_MODEL_FILE")
            or os.getenv("ULTRON_OFFLINE_MODEL_PATH")
        )
        self.model_path = (
            Path(configured_model_path).expanduser()
            if configured_model_path
            else None
        )

        self.context_size = max(512, int(context_size))
        self.threads = threads
        self.gpu_layers = max(0, int(gpu_layers))
        self._model = None
        self._load_error: Optional[str] = None

    def is_available(self) -> bool:
        return bool(
            self.model_path
            and self.model_path.is_file()
            and self.model_path.suffix.lower() == ".gguf"
        )

    def get_status(self) -> Dict[str, object]:
        model_file_found = self.is_available()
        model_loaded = self._model is not None
        return {
            "model_configured": self.model_path is not None,
            "model_file_found": model_file_found,
            "runtime_installed": (
                importlib.util.find_spec("llama_cpp") is not None
            ),
            "model_loaded": model_loaded,
            "operational": model_loaded,
            "model_path": str(self.model_path) if self.model_path else None,
            "last_error": self._load_error,
        }

    def load(self) -> bool:
        if self._model is not None:
            return True

        if not self.is_available():
            self._load_error = (
                "A valid local GGUF model file has not been configured."
            )
            return False

        try:
            from llama_cpp import Llama
        except ImportError:
            self._load_error = (
                "llama-cpp-python is not installed. "
                "Install it before using the offline model."
            )
            return False

        try:
            options = {
                "model_path": str(self.model_path),
                "n_ctx": self.context_size,
                "n_gpu_layers": self.gpu_layers,
                "verbose": False,
            }

            if self.threads is not None:
                options["n_threads"] = max(1, int(self.threads))

            self._model = Llama(**options)
            self._load_error = None
            return True

        except Exception as exc:
            self._load_error = f"Could not load local model: {exc}"
            self._model = None
            return False

    @staticmethod
    def _format_prompt(messages: List[Dict[str, str]]) -> str:
        if not isinstance(messages, list) or not messages:
            raise ValueError("At least one message is required.")

        sections = []

        for item in messages:
            if not isinstance(item, dict):
                raise ValueError("Each message must be a dictionary.")

            role = str(item.get("role", "")).strip().lower()
            content = str(item.get("content", "")).strip()

            if role not in {"system", "user", "assistant"}:
                raise ValueError(f"Unsupported message role: {role}")

            if content:
                sections.append(f"{role.upper()}: {content}")

        if not sections:
            raise ValueError("No usable message content was supplied.")

        sections.append("ASSISTANT:")
        return "\n\n".join(sections)

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        if not self.load():
            raise RuntimeError(self._load_error or "Offline model is unavailable.")

        prompt = self._format_prompt(messages)

        try:
            result = self._model(
                prompt,
                max_tokens=max(1, int(max_tokens)),
                temperature=max(0.0, min(float(temperature), 2.0)),
                stop=["\nUSER:", "\nSYSTEM:"],
            )

            text = result["choices"][0]["text"].strip()

            if not text:
                raise RuntimeError("The offline model returned an empty response.")

            return text

        except Exception as exc:
            raise RuntimeError(f"Offline generation failed: {exc}") from exc

    def unload(self) -> None:
        self._model = None

    @property
    def last_error(self) -> Optional[str]:
        return self._load_error
