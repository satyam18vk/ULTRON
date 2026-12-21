"""Tracks optional subsystem dependencies."""
class DependencyManager:
    def __init__(self): self._dependencies={}
    def register(self,name,dependencies=()): self._dependencies[name]=tuple(dependencies)
    def check(self):
        missing=[]
        for name,deps in self._dependencies.items():
            for dep in deps:
                try: __import__(dep)
                except ImportError: missing.append({"module":name,"dependency":dep})
        return missing
