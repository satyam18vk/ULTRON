"""In-process event dispatcher."""
from collections import defaultdict
class EventManager:
    def __init__(self): self._listeners=defaultdict(list)
    def subscribe(self,event,callback): self._listeners[event].append(callback)
    def publish(self,event,payload=None):
        return [cb(payload) for cb in tuple(self._listeners[event])]
