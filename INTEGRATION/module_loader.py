"""Imports explicitly allowlisted Python modules."""
import importlib
class ModuleLoader:
    def __init__(self,allowlist=()): self.allowlist=set(allowlist)
    def load(self,module_name):
        if module_name not in self.allowlist: raise PermissionError("Module is not allowlisted.")
        return importlib.import_module(module_name)
