"""Wake phrase matcher only; a match is not authentication."""
class WakeWord:
    def __init__(self,phrases=None): self.phrases={str(x).lower() for x in (phrases or ["ultron"])}
    def detect(self,text): return any(p in str(text).lower() for p in self.phrases)
