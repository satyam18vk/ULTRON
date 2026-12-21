"""Simple in-memory task manager."""
from uuid import uuid4
from datetime import datetime,timezone
from threading import RLock
class TaskManager:
    def __init__(self): self._tasks={}; self._lock=RLock()
    def create(self,title,description=""):
        if not isinstance(title,str) or not title.strip() or len(title)>200: raise ValueError("invalid title")
        item={"id":uuid4().hex,"title":title.strip(),"description":str(description)[:1000],"completed":False,"created_at":datetime.now(timezone.utc).isoformat()}
        with self._lock: self._tasks[item["id"]]=item
        return dict(item)
    def list(self):
        with self._lock: return [dict(x) for x in self._tasks.values()]
    def update(self,task_id,title=None,description=None):
        with self._lock:
            x=self._tasks.get(task_id)
            if not x:return None
            if title is not None:
                if not isinstance(title,str) or not title.strip() or len(title)>200: raise ValueError("invalid title")
                x["title"]=title.strip()
            if description is not None:x["description"]=str(description)[:1000]
            return dict(x)
    def complete(self,task_id):
        with self._lock:
            if task_id not in self._tasks:return False
            self._tasks[task_id]["completed"]=True;return True
    def delete(self,task_id):
        with self._lock:return self._tasks.pop(task_id,None) is not None
