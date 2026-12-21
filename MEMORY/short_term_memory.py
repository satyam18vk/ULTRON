"""Temporary mode-scoped memory with expiration."""

import threading
import time

from SECURITY.memory_access import MemoryAccess


class ShortTermMemory:
    def __init__(self, max_items=100, ttl_seconds=3600, memory_access=None):
        self.max_items = max(1, int(max_items))
        self.ttl_seconds = max(1, int(ttl_seconds))
        self._items = []
        self._lock = threading.RLock()
        self.memory_access = memory_access or MemoryAccess()

    def _bind_access(self, memory_access):
        self.memory_access = memory_access or MemoryAccess()

    def _purge_expired(self):
        now = time.time()
        self._items = [item for item in self._items if item["expires_at"] > now]

    @staticmethod
    def _scope_record(item):
        return {"access_mode": item.get("metadata", {}).get("access_mode", "guest")}

    def add(self, content, session_id="default", metadata=None):
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content must be non-empty text.")
        metadata = dict(metadata or {})
        scope = metadata.get("access_mode", "guest")
        record = {"access_mode": scope}
        if not self.memory_access.can_create_temporary(record):
            raise PermissionError("Temporary memory access denied.")
        now = time.time()
        item = {
            "content": content.strip(),
            "session_id": str(session_id),
            "created_at": now,
            "expires_at": now + self.ttl_seconds,
            "metadata": metadata,
        }
        with self._lock:
            self._purge_expired()
            self._items.append(item)
            self._items = self._items[-self.max_items:]
        return dict(item)

    def get(self, session_id="default"):
        with self._lock:
            self._purge_expired()
            return [
                dict(item) for item in self._items
                if item["session_id"] == str(session_id)
                and self.memory_access.can_read(self._scope_record(item))
            ]

    def clear_session(self, session_id):
        with self._lock:
            before = len(self._items)
            self._items = [
                item for item in self._items
                if item["session_id"] != str(session_id)
                or not self.memory_access.can_create_temporary(
                    self._scope_record(item)
                )
            ]
            return before - len(self._items)

    def clear(self):
        with self._lock:
            hidden = [
                item for item in self._items
                if not self.memory_access.can_create_temporary(
                    self._scope_record(item)
                )
            ]
            self._items = hidden

    def count(self):
        with self._lock:
            self._purge_expired()
            return sum(
                self.memory_access.can_read(self._scope_record(item))
                for item in self._items
            )
