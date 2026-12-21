"""Coordinator for external documents; never writes to personal memory."""
from KNOWLEDGE.document_processor import DocumentProcessor
from KNOWLEDGE.embedding_manager import EmbeddingManager
from KNOWLEDGE.vector_store import VectorStore
from KNOWLEDGE.retrieval_engine import RetrievalEngine
from KNOWLEDGE.source_tracker import SourceTracker
from KNOWLEDGE.knowledge_guard import KnowledgeGuard
from KNOWLEDGE.knowledge_updater import KnowledgeUpdater
class KnowledgeManager:
    def __init__(self):
        self.guard=KnowledgeGuard(); self.processor=DocumentProcessor()
        self.store=VectorStore(EmbeddingManager()); self.sources=SourceTracker()
        self.updater=KnowledgeUpdater(self.processor,self.store,self.sources)
        self.retriever=RetrievalEngine(self.store)
    def add_text(self,text,source="manual",metadata=None):
        self.guard.validate(text); return self.updater.add_text(text,source,metadata)
    def query(self,question,limit=5): return self.retriever.retrieve(question,limit)
