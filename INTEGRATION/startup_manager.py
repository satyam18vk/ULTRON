"""Runs startup validation and explicit initializers."""
class StartupManager:
    def __init__(self,validator=None): self.validator=validator; self._initializers=[]
    def register(self,initializer): self._initializers.append(initializer)
    def start(self,config=None):
        if self.validator:
            result=self.validator.validate(config or {})
            if not result["valid"]: raise ValueError("; ".join(result["errors"]))
        return [fn() for fn in self._initializers]
