"""Model registration and availability management for ULTRON."""

from dataclasses import dataclass, field
from pathlib import Path
from threading import RLock
from typing import Any, Dict, Optional


@dataclass
class ModelInfo:
    name: str
    provider: str
    model_id: str
    available: bool = False
    loaded: bool = False
    local_path: Optional[str] = None
    capabilities: tuple = field(default_factory=tuple)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ModelManager:
    """Tracks model metadata and delegates actual loading to model clients."""

    def __init__(self):
        self._models = {}
        self._lock = RLock()

    def register_model(self, model_info):
        if not isinstance(model_info, ModelInfo):
            raise TypeError("Expected ModelInfo.")

        if not model_info.name.strip():
            raise ValueError("Model name cannot be empty.")

        with self._lock:
            self._models[model_info.name] = model_info

        return model_info

    def get_model(self, name):
        with self._lock:
            return self._models.get(name)

    def list_models(self):
        with self._lock:
            return list(self._models.values())

    def update_status(self, name, available=None, loaded=None):
        with self._lock:
            model = self._models.get(name)
            if model is None:
                raise KeyError("Unknown model: {}".format(name))

            if available is not None:
                model.available = bool(available)
            if loaded is not None:
                model.loaded = bool(loaded)

            return model

    def check_local_model(self, path):
        model_path = Path(path).expanduser()
        return model_path.is_file() and model_path.stat().st_size > 0

    def register_local_model(
        self,
        name,
        path,
        capabilities=("chat",),
        metadata=None,
    ):
        model_path = Path(path).expanduser().resolve()
        available = self.check_local_model(model_path)

        info = ModelInfo(
            name=name,
            provider="offline",
            model_id=model_path.name,
            available=available,
            loaded=False,
            local_path=str(model_path),
            capabilities=tuple(capabilities),
            metadata=dict(metadata or {}),
        )

        return self.register_model(info)

    def remove_model(self, name):
        with self._lock:
            return self._models.pop(name, None) is not None

    def get_available_models(self, provider=None):
        with self._lock:
            return [
                model
                for model in self._models.values()
                if model.available
                and (provider is None or model.provider == provider)
            ]
