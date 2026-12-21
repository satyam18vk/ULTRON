"""Simple amplitude-based VAD for numeric PCM samples."""
class VoiceActivityDetector:
    def __init__(self,threshold=0.015): self.threshold=float(threshold)
    def is_speech(self,samples):
        values=list(samples or [])
        return bool(values) and sum(abs(float(x)) for x in values)/len(values)>=self.threshold
