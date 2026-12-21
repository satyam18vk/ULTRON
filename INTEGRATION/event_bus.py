"""Small synchronous event bus."""
from collections import defaultdict
class EventBus:
    def __init__(self): self._subs=defaultdict(list)
    def subscribe(self,event,handler): self._subs[event].append(handler)
    def publish(self,event,data=None): return [fn(data) for fn in tuple(self._subs[event])]
