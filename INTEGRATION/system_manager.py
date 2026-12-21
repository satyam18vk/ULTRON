"""Top-level dependency container for the ULTRON foundation."""
from SECURITY.security_manager import SecurityManager
from MEMORY.memory_manager import MemoryManager
from KNOWLEDGE.knowledge_manager import KnowledgeManager
from CONNECTIVITY.connectivity_manager import ConnectivityManager
from TOOLS.tool_manager import ToolManager
from INTEGRATION.event_bus import EventBus
from INTEGRATION.shutdown_manager import ShutdownManager

class AuthorizedMemory:
    """Memory facade that enforces security before every memory operation."""
    def __init__(self, manager, security): self._manager=manager; self._security=security
    def remember_temporarily(self,*args,**kwargs):
        return self._manager.remember_temporarily(*args,**kwargs)
    def remember(self,*args,**kwargs):
        return self._manager.remember(*args,**kwargs)
    def recall(self,*args,**kwargs):
        return self._manager.recall(*args,**kwargs)
    def clear_session(self,*args,**kwargs): return self._manager.end_session(*args,**kwargs)

class SystemManager:
    def __init__(self, security=None):
        self.security=security or SecurityManager()
        self._memory=MemoryManager(security=self.security)
        self.memory=AuthorizedMemory(self._memory,self.security)
        self.knowledge=KnowledgeManager()
        self.connectivity=ConnectivityManager()
        self.tools=ToolManager(); self.events=EventBus(); self.shutdown_manager=ShutdownManager()
    def status(self):
        display_mode = "normal" if self.security.mode == "secret" else self.security.mode
        return {"mode":display_mode,"tools":list(self.tools.names()),
                "connectivity_checked":getattr(self.connectivity.status,"last_checked",None) is not None}
    def shutdown(self): return self.shutdown_manager.shutdown()
