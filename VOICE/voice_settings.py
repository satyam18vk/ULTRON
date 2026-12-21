"""Safe defaults for voice subsystem."""
DEFAULTS={"language":"en","auto_listen":False,"store_audio":False,"wake_word_enabled":False}
class VoiceSettings:
    def __init__(self,values=None): self.values=dict(DEFAULTS); self.values.update(values or {})
    def get(self,key,default=None): return self.values.get(key,default)
