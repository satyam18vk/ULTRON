"""Simple extractive summarization without external AI calls."""
import re

from SECURITY.memory_access import MemoryAccess


class MemorySummarizer:
    def __init__(self, max_sentences=5, max_characters=1200,
                 memory_access=None):
        self.max_sentences = max(1, int(max_sentences))
        self.max_characters = max(100, int(max_characters))
        self.memory_access = memory_access or MemoryAccess()

    def summarize(self, text):
        if not isinstance(text, str):
            raise TypeError("Text to summarize must be a string.")
        text = text.strip()
        if not text:
            return ""

        sentences = re.split(r"(?<=[.!?])\s+", text)
        selected = []
        total = 0
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if total + len(sentence) > self.max_characters:
                break
            selected.append(sentence)
            total += len(sentence)
            if len(selected) >= self.max_sentences:
                break
        return " ".join(selected)

    def summarize_memories(self, records):
        if not isinstance(records, list):
            raise TypeError("Records must be a list.")
        contents = [
            str(record.get("content", "")).strip()
            for record in records
            if isinstance(record, dict) and not record.get("deleted", False)
            and self.memory_access.can_read(record)
        ]
        return self.summarize(" ".join(contents))
