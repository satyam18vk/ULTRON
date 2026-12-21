"""Simple in-memory notification queue."""
from collections import deque
class NotificationManager:
    def __init__(self): self._items=deque()
    def notify(self,message,level="info"): self._items.append({"message":str(message),"level":str(level)})
    def drain(self):
        items=list(self._items); self._items.clear(); return items
