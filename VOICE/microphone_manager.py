"""Microphone adapter boundary; hardware backend is optional."""
class MicrophoneManager:
    def __init__(self,backend=None): self.backend=backend
    def listen(self): 
        if not self.backend: raise RuntimeError("No microphone backend configured.")
        return self.backend.listen()
