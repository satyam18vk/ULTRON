"""Speaker adapter boundary."""
class SpeakerManager:
    def __init__(self,backend=None): self.backend=backend
    def speak(self,text):
        if not self.backend: return False
        self.backend.speak(str(text)); return True
