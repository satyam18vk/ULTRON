"""Archive and restore memories using lifecycle flags."""
from datetime import datetime, timezone


class MemoryArchive:
    def __init__(self, long_term_memory):
        self.storage = long_term_memory

    def archive(self, memory_id):
        with self.storage._lock:
            records = self.storage._read_all()
            for record in records:
                if record.get("id") == memory_id:
                    if not self.storage.memory_access.can_write(record):
                        return False
                    if record.get("deleted", False):
                        raise ValueError("Deleted memory cannot be archived.")
                    record["archived"] = True
                    record["updated_at"] = datetime.now(
                        timezone.utc
                    ).isoformat()
                    self.storage._write_all(records)
                    return True
        return False

    def restore(self, memory_id):
        with self.storage._lock:
            records = self.storage._read_all()
            for record in records:
                if record.get("id") == memory_id:
                    if not self.storage.memory_access.can_write(record):
                        return False
                    if record.get("deleted", False):
                        raise ValueError("Deleted memory cannot be restored.")
                    record["archived"] = False
                    record["updated_at"] = datetime.now(
                        timezone.utc
                    ).isoformat()
                    self.storage._write_all(records)
                    return True
        return False

    def list_archived(self):
        return [
            record for record in self.storage._read_all()
            if record.get("archived", False)
            and not record.get("deleted", False)
            and self.storage.memory_access.can_read(record)
        ]
