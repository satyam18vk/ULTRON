"""Checks availability of ULTRON's local offline model."""

import os
from pathlib import Path


class OfflineRuntimeManager:
    def __init__(self, model_path=None):
        self.model_path = (
            model_path
            or os.getenv("ULTRON_OFFLINE_MODEL_PATH")
            or os.getenv("ULTRON_OFFLINE_MODEL_FILE")
            or ""
        )

    def is_available(self):
        if not self.model_path:
            return False

        try:
            path = Path(self.model_path).expanduser()
            return path.is_file() and os.access(path, os.R_OK)
        except (OSError, ValueError):
            return False

    def get_status(self):
        return {
            "model_configured": bool(self.model_path),
            "model_available": self.is_available(),
            "model_path": self.model_path or None,
        }
