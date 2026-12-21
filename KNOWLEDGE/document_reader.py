"""Reads supported UTF-8 text and Markdown files without executing content."""
from pathlib import Path
class DocumentReader:
    SUPPORTED={".txt",".md",".csv",".json"}
    def read(self, path):
        p=Path(path)
        if p.suffix.lower() not in self.SUPPORTED: raise ValueError("Only TXT, Markdown, CSV and JSON files are supported.")
        return p.read_text(encoding="utf-8")
