"""Tracks provenance for indexed knowledge documents."""
from datetime import datetime, timezone
class SourceTracker:
    def __init__(self): self._sources={}
    def add(self, source_id, source, metadata=None):
        self._sources[str(source_id)]={"source":str(source),"metadata":dict(metadata or {}),"added_at":datetime.now(timezone.utc).isoformat()}
        return self.get(source_id)
    def get(self, source_id): return self._sources.get(str(source_id))
    def all(self): return [dict(v,source_id=k) for k,v in self._sources.items()]
    def remove(self, source_id): return self._sources.pop(str(source_id),None) is not None
