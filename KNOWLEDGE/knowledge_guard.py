"""Validates and bounds external knowledge input."""
class KnowledgeGuard:
    def __init__(self,max_chars=2_000_000): self.max_chars=int(max_chars)
    def validate(self,text):
        if not isinstance(text,str): raise TypeError("Knowledge content must be text.")
        if len(text)>self.max_chars: raise ValueError("Document exceeds configured size limit.")
        if not text.strip(): raise ValueError("Document is empty.")
        return True
