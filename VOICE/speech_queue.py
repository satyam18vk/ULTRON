"""Thread-safe FIFO speech queue."""
from collections import deque
from threading import Lock
class SpeechQueue:
    def __init__(self): self._q=deque(); self._lock=Lock()
    def put(self,text):
        with self._lock: self._q.append(str(text))
    def get(self):
        with self._lock: return self._q.popleft() if self._q else None
    def clear(self):
        with self._lock: self._q.clear()
    def __len__(self):
        with self._lock: return len(self._q)
