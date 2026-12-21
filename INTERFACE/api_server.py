"""API server adapter boundary. Network serving is intentionally opt-in."""
class APIServer:
    def __init__(self,app=None): self.app=app; self.running=False
    def start(self):
        if self.app is None: raise RuntimeError("No API application configured.")
        self.running=True; return True
    def stop(self): self.running=False
