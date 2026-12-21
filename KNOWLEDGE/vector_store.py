"""Small in-memory lexical vector store; not a neural embedding database."""
from KNOWLEDGE.embedding_manager import EmbeddingManager
class VectorStore:
    def __init__(self, embedder=None): self.embedder=embedder or EmbeddingManager(); self._items={}
    def add(self, item_id, text, metadata=None):
        self._items[str(item_id)]={"text":str(text),"metadata":dict(metadata or {}),"vector":self.embedder.embed(text)}
    def search(self, query, limit=5):
        q=self.embedder.embed(query)
        ranked=[(self.embedder.similarity(q,x["vector"]),k,x) for k,x in self._items.items()]
        ranked.sort(reverse=True,key=lambda x:x[0])
        return [{"id":k,"text":x["text"],"metadata":x["metadata"],"score":score} for score,k,x in ranked[:max(0,int(limit))] if score>0]
    def delete(self,item_id): return self._items.pop(str(item_id),None) is not None
    def clear(self): self._items.clear()
