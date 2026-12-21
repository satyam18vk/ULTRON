"""Validated editing of existing persistent memory records."""
from datetime import datetime, timezone
from MEMORY.memory_privacy import MemoryPrivacy


class MemoryEditor:
    ALLOWED_FIELDS = {
        "content", "memory_type", "importance",
        "sensitivity", "owner_only", "tags",
    }

    def __init__(self, long_term_memory, privacy=None):
        self.storage = long_term_memory
        self.privacy = privacy or MemoryPrivacy()

    def update(self, memory_id, changes):
        if not isinstance(changes, dict) or not changes:
            raise ValueError("Changes must be a non-empty dictionary.")
        invalid = set(changes) - self.ALLOWED_FIELDS
        if invalid:
            raise ValueError(
                "Unsupported fields: " + ", ".join(sorted(invalid))
            )

        with self.storage._lock:
            records = self.storage._read_all()
            for record in records:
                if record.get("id") != memory_id:
                    continue
                if record.get("deleted", False):
                    raise ValueError("Deleted memory cannot be edited.")
                if not self.storage.memory_access.can_write(record):
                    return None

                updated = dict(record)
                updated.update(changes)
                if "content" in updated:
                    if not isinstance(updated["content"], str):
                        raise TypeError("Content must be text.")
                    updated["content"] = updated["content"].strip()
                if "importance" in updated:
                    updated["importance"] = max(
                        1, min(5, int(updated["importance"]))
                    )
                if "tags" in updated and not isinstance(updated["tags"], list):
                    raise TypeError("Tags must be a list.")

                updated = self.privacy.sanitize_record(updated)
                if not self.storage.memory_access.can_write(updated):
                    return None
                updated["updated_at"] = datetime.now(
                    timezone.utc
                ).isoformat()
                record.clear()
                record.update(updated)
                self.storage._write_all(records)
                return dict(record)
        return None
