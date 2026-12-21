"""Runs registered cleanup callbacks once, in reverse registration order."""
class ShutdownManager:
    def __init__(self): self._callbacks=[]; self._done=False
    def register(self,callback):
        if not callable(callback): raise TypeError("callback must be callable")
        self._callbacks.append(callback)
    def shutdown(self):
        if self._done: return []
        errors=[]
        for callback in reversed(self._callbacks):
            try: callback()
            except Exception as exc: errors.append(type(exc).__name__)
        self._done=True; return errors
