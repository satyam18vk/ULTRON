"""Central configuration for the ULTRON AI system."""

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent


def get_data_directory():
    configured = os.getenv("ULTRON_DATA_DIR")
    if configured:
        return Path(configured).expanduser().resolve()
    return PROJECT_ROOT / "STORAGE"


@dataclass(frozen=True)
class Settings:
    app_name: str = "ULTRON"
    app_version: str = "1.0.0"
    default_language: str = "en"
    supported_languages: tuple = ("en", "hi")
    ai_mode: str = os.getenv("ULTRON_AI_MODE", "").lower()
    online_provider: str = os.getenv("ULTRON_ONLINE_PROVIDER", "none").lower()
    offline_enabled: bool = os.getenv(
        "ULTRON_OFFLINE_ENABLED", "true"
    ).lower() == "true"
    online_model: str = os.getenv("ULTRON_ONLINE_MODEL", "")
    offline_model_path: str = os.getenv("ULTRON_OFFLINE_MODEL_PATH", "")
    data_directory: Path = get_data_directory()

    @property
    def memory_directory(self):
        return self.data_directory / "memory"

    @property
    def knowledge_directory(self):
        return self.data_directory / "knowledge"

    @property
    def conversation_directory(self):
        return self.data_directory / "conversations"

    @property
    def logs_directory(self):
        return self.data_directory / "logs"

    def validate(self):
        if self.ai_mode and self.ai_mode not in ("online", "offline"):
            raise ValueError("AI mode must be online or offline.")
        if self.default_language not in self.supported_languages:
            raise ValueError("Unsupported default language.")
        if self.ai_mode == "offline" and not self.offline_enabled:
            raise ValueError("Offline mode is disabled.")
        return True

    def prepare_storage(self):
        self.validate()
        for directory in (
            self.data_directory,
            self.memory_directory,
            self.knowledge_directory,
            self.conversation_directory,
            self.logs_directory,
        ):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
