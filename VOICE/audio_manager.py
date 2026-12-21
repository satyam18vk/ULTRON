"""Coordinates microphone input and speaker output adapters."""
class AudioManager:
    def __init__(self,microphone=None,speaker=None): self.microphone=microphone; self.speaker=speaker
    def listen(self): return self.microphone.listen() if self.microphone else None
    def speak(self,text): return self.speaker.speak(str(text)) if self.speaker else False
