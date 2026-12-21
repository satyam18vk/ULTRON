"""Reports subsystem health from registered check functions."""
class HealthMonitor:
    def __init__(self): self._checks={}
    def register(self,name,check): self._checks[name]=check
    def check_all(self):
        result={}
        for name,fn in self._checks.items():
            try: result[name]={"ok":bool(fn()),"error":None}
            except Exception as exc: result[name]={"ok":False,"error":type(exc).__name__}
        return result
