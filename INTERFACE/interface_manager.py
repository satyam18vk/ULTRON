"""Registers and dispatches to configured interface adapters."""
class InterfaceManager:
    def __init__(self): self._interfaces={}
    def register(self,name,adapter): self._interfaces[str(name)]=adapter
    def get(self,name): return self._interfaces.get(str(name))
    def names(self): return tuple(sorted(self._interfaces))
    def dispatch(self,name,method,*args,**kwargs):
        adapter=self.get(name)
        if adapter is None: raise KeyError("Interface is not registered.")
        fn=getattr(adapter,method,None)
        if not callable(fn): raise AttributeError("Interface method is unavailable.")
        return fn(*args,**kwargs)
