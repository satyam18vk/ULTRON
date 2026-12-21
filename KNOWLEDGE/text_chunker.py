"""Splits text into overlapping, bounded chunks."""
class TextChunker:
    def __init__(self, chunk_size=800, overlap=100):
        self.chunk_size=max(100,int(chunk_size)); self.overlap=max(0,min(int(overlap),self.chunk_size//2))
    def chunk(self, text):
        words=str(text).split()
        if not words: return []
        chunks=[]; step=self.chunk_size-self.overlap
        # chunk_size is measured in words for predictable lightweight behavior.
        for i in range(0,len(words),step):
            part=" ".join(words[i:i+self.chunk_size])
            if part: chunks.append(part)
        return chunks
