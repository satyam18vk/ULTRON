"""Explicit command dispatch interface."""
class CommandInterface:
    def __init__(self): self._handlers={}
    def register(self,name,handler):
        if not callable(handler): raise TypeError("handler must be callable")
        self._handlers[str(name).lower()]=handler
    def execute(self,name,*args,**kwargs):
        handler=self._handlers.get(str(name).lower())
        if not handler: raise KeyError("Unknown command.")
        return handler(*args,**kwargs)
