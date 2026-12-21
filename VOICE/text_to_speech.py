"""Text-to-speech adapter."""
class TextToSpeech:
    def __init__(self,backend=None,language="en"): self.backend=backend; self.language=language
    def synthesize(self,text):
        if not self.backend: raise RuntimeError("Configure a text-to-speech backend first.")
        return self.backend.synthesize(str(text),language=self.language)
