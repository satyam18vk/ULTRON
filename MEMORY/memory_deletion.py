"""Soft deletion and permanent deletion of memory records."""
from datetime import datetime, timezone


class MemoryDeletion:
    def __init__(self, long_term_memory):
        self.storage = long_term_memory

    def soft_delete(self, memory_id):
        with self.storage._lock:
            records = self.storage._read_all()
            for record in records:
                if record.get("id") == memory_id:
                    if not self.storage.memory_access.can_write(record):
                        return False
                    if record.get("deleted", False):
                        return False
                    record["deleted"] = True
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
                    if not record.get("deleted", False):
                        return False
                    record["deleted"] = False
                    record["updated_at"] = datetime.now(
                        timezone.utc
                    ).isoformat()
                    self.storage._write_all(records)
                    return True
        return False

    def permanently_delete(self, memory_id):
        with self.storage._lock:
            records = self.storage._read_all()
            remaining = [
                item for item in records if item.get("id") != memory_id
            ]
            if len(remaining) == len(records):
                return False
            removed = next(item for item in records if item.get("id") == memory_id)
            if not self.storage.memory_access.can_write(removed):
                return False
            self.storage._write_all(remaining)
            return True

    def purge_deleted(self):
        with self.storage._lock:
            records = self.storage._read_all()
            remaining = []
            removed = 0
            for item in records:
                if item.get("deleted", False) and self.storage.memory_access.can_write(item):
                    removed += 1
                else:
                    remaining.append(item)
            if removed:
                self.storage._write_all(remaining)
            return removed
