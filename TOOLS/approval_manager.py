"""Explicit, expiring approval requests for side-effecting tools."""
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from threading import RLock
from uuid import uuid4

@dataclass
class ApprovalRequest:
    request_id: str
    action: str
    description: str
    created_at: str
    expires_at: str
    status: str = "pending"

class ApprovalManager:
    def __init__(self, ttl_seconds: int = 120):
        if not 1 <= ttl_seconds <= 3600: raise ValueError("ttl_seconds must be 1..3600")
        self.ttl_seconds=ttl_seconds; self._items={}; self._lock=RLock()
    def request(self, action: str, description: str="") -> dict:
        if not isinstance(action,str) or not action.strip(): raise ValueError("action required")
        now=datetime.now(timezone.utc)
        item=ApprovalRequest(uuid4().hex, action.strip(), str(description)[:300], now.isoformat(), (now+timedelta(seconds=self.ttl_seconds)).isoformat())
        with self._lock: self._items[item.request_id]=item
        return asdict(item)
    def _get(self, request_id):
        item=self._items.get(request_id)
        if item and item.status=="pending" and datetime.now(timezone.utc)>=datetime.fromisoformat(item.expires_at): item.status="expired"
        return item
    def pending(self):
        with self._lock: return [asdict(x) for x in self._items.values() if self._get(x.request_id) and x.status=="pending"]
    def decide(self, request_id: str, action: str, approved: bool) -> bool:
        with self._lock:
            item=self._get(request_id)
            if not item or item.status!="pending" or item.action!=action: return False
            item.status="approved" if approved is True else "rejected"; return True
    def is_approved(self, request_id: str, action: str) -> bool:
        with self._lock:
            item=self._get(request_id); return bool(item and item.status=="approved" and item.action==action)
    def get(self, request_id):
        with self._lock:
            item=self._get(request_id); return asdict(item) if item else None
