"""Mode-aware coordinator for ULTRON memory operations."""

from MEMORY.memory_privacy import MemoryPrivacy
from MEMORY.memory_classifier import MemoryClassifier
from MEMORY.short_term_memory import ShortTermMemory
from MEMORY.long_term_memory import LongTermMemory
from SECURITY.memory_access import MemoryAccess


class MemoryManager:
    def __init__(
        self,
        short_term=None,
        long_term=None,
        privacy=None,
        classifier=None,
        security=None,
    ):
        self.security = security
        self.memory_access = (
            security.memory_access if security else MemoryAccess()
        )
        self.short_term = short_term or ShortTermMemory(
            memory_access=self.memory_access
        )
        self.long_term = long_term or LongTermMemory(
            memory_access=self.memory_access
        )
        self.privacy = privacy or MemoryPrivacy()
        self.classifier = classifier or MemoryClassifier()
        self.short_term._bind_access(self.memory_access)
        self.long_term._bind_access(self.memory_access)

    def remember_temporarily(self, content, session_id="default", metadata=None):
        if self.privacy.contains_sensitive_data(content):
            raise PermissionError("Sensitive data cannot enter memory.")
        scope = self.memory_access.mode
        access_mode = "secret" if scope == "secret" else (
            "owner" if scope == "owner" else "guest"
        )
        clean = self.privacy.redact(content)
        return self.short_term.add(
            clean,
            session_id=session_id,
            metadata={**dict(metadata or {}), "access_mode": access_mode},
        )

    def remember(self, content, metadata=None):
        metadata = dict(metadata or {})
        if metadata.get("guest_data"):
            raise PermissionError(
                "Guest session data must not be stored permanently."
            )
        mode = self.memory_access.mode
        if mode == "normal":
            raise PermissionError("Owner authentication is required.")
        if mode == "owner" and metadata.get("sensitivity") == "secret":
            raise PermissionError("Memory access denied.")
        if mode == "owner" and (
            metadata.get("access_mode", "owner") == "secret"
            or metadata.get("sensitivity") == "secret"
        ):
            raise PermissionError("Memory access denied.")
        if mode == "secret" and metadata.get("access_mode", "secret") == "guest":
            raise PermissionError("Memory access denied.")

        classification = self.classifier.classify(content, metadata)
        requested_scope = metadata.get("access_mode")
        if requested_scope is None:
            requested_scope = "secret" if mode == "secret" else "owner"
        if requested_scope not in {"owner", "secret"}:
            raise PermissionError("Permanent memory access denied.")
        if mode == "owner" and requested_scope != "owner":
            raise PermissionError("Memory access denied.")

        classification["access_mode"] = requested_scope
        classification["owner_only"] = requested_scope != "guest"
        if requested_scope == "secret":
            classification["sensitivity"] = "secret"
        record = {
            "content": content,
            **classification,
            "tags": metadata.get("tags", []),
            "source": metadata.get("source", "conversation"),
        }
        clean = self.privacy.sanitize_record(record)
        return self.long_term.add(
            clean["content"],
            metadata={
                **classification,
                "tags": clean["tags"],
                "source": clean["source"],
            },
        )

    def recall(self, memory_id):
        record = self.long_term.get(memory_id)
        if record is None or not self.privacy.is_allowed(record):
            return None
        return record

    def get_session_memory(self, session_id="default"):
        return self.short_term.get(session_id)

    def end_session(self, session_id):
        self.short_term.clear_session(session_id)

    def get_status(self):
        return {
            "short_term_count": self.short_term.count(),
            "long_term_count": len(self.long_term.list_all()),
            "persistent_storage": "local_json",
        }
