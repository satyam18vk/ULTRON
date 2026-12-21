"""In-memory allowlisted tool registry."""
from threading import RLock
class ToolManager:
    def __init__(self): self._tools={}; self._lock=RLock()
    def register(self, name, handler, description="", schema=None, requires_approval=False, replace=False):
        if not isinstance(name,str) or not name.isidentifier() or not callable(handler): raise ValueError("invalid tool registration")
        entry={"name":name,"handler":handler,"description":str(description)[:300],"schema":schema or {},"requires_approval":bool(requires_approval)}
        with self._lock:
            if name in self._tools and not replace: raise ValueError("tool already registered")
            self._tools[name]=entry
        return self.describe(name)
    def unregister(self,name):
        with self._lock: return self._tools.pop(name,None) is not None
    def get(self,name):
        with self._lock: return self._tools.get(name)
    def describe(self,name=None):
        with self._lock:
            vals=[self._tools[name]] if name in self._tools else list(self._tools.values()) if name is None else []
            return [{k:v for k,v in x.items() if k!="handler"} for x in vals]
    def names(self):
        with self._lock: return tuple(sorted(self._tools))
