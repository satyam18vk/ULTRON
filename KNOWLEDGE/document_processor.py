"""Converts a text document into safe indexed chunks."""
import hashlib
from KNOWLEDGE.text_chunker import TextChunker
class DocumentProcessor:
    def __init__(self, chunker=None): self.chunker=chunker or TextChunker()
    def process(self, text, source="manual"):
        content=str(text)
        doc_id=hashlib.sha256((str(source)+content).encode("utf-8")).hexdigest()[:20]
        return {"document_id":doc_id,"source":str(source),"chunks":self.chunker.chunk(content)}
