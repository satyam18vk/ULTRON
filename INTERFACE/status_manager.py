"""Tracks high-level runtime status."""
class StatusManager:
    def __init__(self): self._status={"state":"stopped","message":""}
    def update(self,state,message=""): self._status={"state":str(state),"message":str(message)}; return self.get()
    def get(self): return dict(self._status)
