"""Non-executing selection of a registered tool."""
class ToolSelector:
    def __init__(self, registry): self.registry=registry
    def select(self, name):
        entry=self.registry.get(name)
        if not entry: return {"ok":False,"error":"unknown_tool"}
        return {"ok":True,"tool":name,"description":entry["description"],"schema":entry["schema"],"requires_approval":entry["requires_approval"],"execution_performed":False}
