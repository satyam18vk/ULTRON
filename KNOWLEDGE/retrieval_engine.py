"""Retrieves relevant document chunks with provenance."""
class RetrievalEngine:
    def __init__(self, store): self.store=store
    def retrieve(self, query, limit=5): return self.store.search(query,limit)
