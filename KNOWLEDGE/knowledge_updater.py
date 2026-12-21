"""Coordinates document updates in the local knowledge index."""
class KnowledgeUpdater:
    def __init__(self, processor, store, tracker): self.processor=processor; self.store=store; self.tracker=tracker
    def add_text(self,text,source="manual",metadata=None):
        doc=self.processor.process(text,source)
        self.tracker.add(doc["document_id"],source,metadata)
        for i,chunk in enumerate(doc["chunks"]):
            self.store.add(f'{doc["document_id"]}:{i}',chunk,{"document_id":doc["document_id"],"source":source,"chunk":i})
        return doc["document_id"]
