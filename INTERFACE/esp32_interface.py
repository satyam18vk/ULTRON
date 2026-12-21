"""ESP32 transport adapter; no serial or network connection is opened implicitly."""
class ESP32Interface:
    def __init__(self,transport=None): self.transport=transport
    def send(self,message):
        if not self.transport: raise RuntimeError("ESP32 transport is not configured.")
        return self.transport.send(message)
