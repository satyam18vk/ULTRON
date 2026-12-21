"""In-memory sessions with expiry; no credentials are stored in session metadata."""
import time, uuid
class SessionManager:
    def __init__(self, timeout_seconds=900):
        self.timeout_seconds=max(60,int(timeout_seconds)); self._sessions={}
    def create(self, mode="normal", metadata=None):
        sid=str(uuid.uuid4()); self._sessions[sid]={"mode":mode,"created":time.time(),"last_seen":time.time(),"metadata":dict(metadata or {})}
        return sid
    def get(self, sid):
        item=self._sessions.get(sid)
        if not item: return None
        if time.time()-item["last_seen"] > self.timeout_seconds:
            self._sessions.pop(sid,None); return None
        item["last_seen"]=time.time(); return dict(item)
    def close(self, sid): return self._sessions.pop(sid,None) is not None
    def clear(self): self._sessions.clear()
