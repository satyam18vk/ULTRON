"""Dependency-free lexical vectorizer used as a baseline retrieval representation."""
import re, math
class EmbeddingManager:
    def embed(self, text):
        tokens=re.findall(r"[\w]+",str(text).lower())
        counts={}
        for t in tokens: counts[t]=counts.get(t,0)+1
        norm=math.sqrt(sum(v*v for v in counts.values())) or 1.0
        return {k:v/norm for k,v in counts.items()}
    @staticmethod
    def similarity(a,b): return sum(v*b.get(k,0.0) for k,v in a.items())
