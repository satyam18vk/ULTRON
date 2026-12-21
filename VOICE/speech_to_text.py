"""Speech-to-text adapter; no cloud or microphone dependency is assumed."""
class SpeechToText:
    def __init__(self,backend=None,language="en"): self.backend=backend; self.language=language
    def transcribe(self,audio):
        if not self.backend: raise RuntimeError("Configure a speech recognition backend first.")
        return str(self.backend.transcribe(audio,language=self.language))
