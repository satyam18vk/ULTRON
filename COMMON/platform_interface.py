"""Platform capability interface with conservative defaults."""
class PlatformInterface:
    def __init__(self,platform="unknown"): self.platform=str(platform)
    def capabilities(self): return {"microphone":False,"speaker":False,"hardware_bridge":False}
