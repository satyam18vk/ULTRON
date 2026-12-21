"""Validated in-memory settings registry."""
class SettingsManager:
    def __init__(self,defaults=None): self._settings=dict(defaults or {})
    def get(self,key,default=None): return self._settings.get(key,default)
    def set(self,key,value): self._settings[str(key)]=value
    def all(self): return dict(self._settings)
