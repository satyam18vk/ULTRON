"""Guarded executor for explicitly registered handlers."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError
class ToolExecutor:
    def __init__(self, registry, approvals=None, timeout_seconds=10):
        self.registry=registry; self.approvals=approvals; self.timeout_seconds=max(1,min(int(timeout_seconds),60))
    def execute(self,name,args=None,approval_id=None,dry_run=False):
        entry=self.registry.get(name)
        if not entry: return {"ok":False,"error":"unknown_tool"}
        args=args or {}
        if not isinstance(args,dict): return {"ok":False,"error":"arguments_must_be_object"}
        if dry_run: return {"ok":True,"dry_run":True,"tool":name,"arguments":sorted(args.keys())}
        if entry["requires_approval"] and not (self.approvals and self.approvals.is_approved(approval_id,name)):
            return {"ok":False,"error":"approval_required"}
        try:
            with ThreadPoolExecutor(max_workers=1) as pool: result=pool.submit(entry["handler"],**args).result(timeout=self.timeout_seconds)
            return {"ok":True,"result":result}
        except TimeoutError: return {"ok":False,"error":"tool_timeout"}
        except TypeError: return {"ok":False,"error":"invalid_arguments"}
        except Exception as exc: return {"ok":False,"error":"tool_failed","detail":type(exc).__name__}
