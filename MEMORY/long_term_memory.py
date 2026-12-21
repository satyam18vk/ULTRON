"""Mode-filtered local JSON-based persistent memory storage."""

import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from config import settings
from SECURITY.memory_access import MemoryAccess


class LongTermMemory:
    def __init__(self, storage_path=None, memory_access=None):
        self.storage_path = Path(
            storage_path or settings.memory_directory
        ).expanduser()
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.file_path = self.storage_path / "memories.json"
        self._lock = threading.RLock()
        self.memory_access = memory_access or MemoryAccess()

    def _bind_access(self, memory_access):
        self.memory_access = memory_access or MemoryAccess()

    def _read_all(self):
        if not self.file_path.exists():
            return []
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Memory file root must be a list.")
            return data
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            raise RuntimeError("Memory file could not be read safely.") from exc

    def _write_all(self, records):
        temporary = self.file_path.with_suffix(".tmp")
        try:
            with temporary.open("w", encoding="utf-8") as file:
                json.dump(records, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self.file_path)
        finally:
            if temporary.exists():
                temporary.unlink()

    @staticmethod
    def _new_record(content, metadata=None):
        metadata = dict(metadata or {})
        scope = metadata.get("access_mode")
        if scope not in MemoryAccess.VALID_SCOPES:
            scope = (
                "secret" if metadata.get("sensitivity") == "secret"
                else "owner" if metadata.get("owner_only", True)
                else "guest"
            )
        now = datetime.now(timezone.utc).isoformat()
        return {
            "id": str(uuid.uuid4()),
            "content": content.strip(),
            "created_at": now,
            "updated_at": now,
            "memory_type": metadata.get("memory_type", "fact"),
            "importance": metadata.get("importance", 3),
            "sensitivity": metadata.get(
                "sensitivity", "secret" if scope == "secret" else "normal"
            ),
            "owner_only": scope != "guest",
            "access_mode": scope,
            "tags": list(metadata.get("tags", [])),
            "source": metadata.get("source", "conversation"),
            "archived": False,
            "deleted": False,
        }

    def add(self, content, metadata=None):
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content must be non-empty text.")
        record = self._new_record(content, metadata)
        self.memory_access.require_write(record)
        with self._lock:
            records = self._read_all()
            records.append(record)
            self._write_all(records)
        return dict(record)

    def get(self, memory_id):
        with self._lock:
            for item in self._read_all():
                if (
                    item.get("id") == memory_id
                    and not item.get("deleted", False)
                    and self.memory_access.can_read(item)
                ):
                    return dict(item)
        return None

    def list_all(self, include_archived=False):
        with self._lock:
            return [
                dict(item) for item in self._read_all()
                if not item.get("deleted", False)
                and (include_archived or not item.get("archived", False))
                and self.memory_access.can_read(item)
            ]

    def replace_all(self, records):
        if not isinstance(records, list):
            raise TypeError("Records must be a list.")
        with self._lock:
            current = self._read_all()
            if any(not self.memory_access.can_write(item) for item in current):
                raise PermissionError("Memory access denied.")
            if any(not self.memory_access.can_write(item) for item in records):
                raise PermissionError("Memory access denied.")
            self._write_all(records)
