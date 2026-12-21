"""Read-only, workspace-confined text file reader."""
from pathlib import Path
import re
_SECRET_NAME=re.compile(r"(\.env|credential|secret|password|token|id_rsa|\.pem)",re.I)
_REDACT=re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*[^\s,;]+")
class FileReader:
    def __init__(self,root,max_bytes=200_000):
        self.root=Path(root).expanduser().resolve(strict=True); self.max_bytes=max(1,min(int(max_bytes),2_000_000))
    def read(self,relative_path):
        if not isinstance(relative_path,str) or not relative_path:raise ValueError("path required")
        candidate=(self.root/relative_path).resolve(strict=True)
        if self.root not in candidate.parents and candidate!=self.root:raise PermissionError("outside workspace")
        if not candidate.is_file() or _SECRET_NAME.search(candidate.name):raise PermissionError("file not allowed")
        if candidate.suffix.lower() not in {".txt",".md",".py",".json",".csv",".log"}:raise ValueError("unsupported file type")
        if candidate.stat().st_size>self.max_bytes:raise ValueError("file too large")
        text=candidate.read_text(encoding="utf-8")
        return _REDACT.sub(r"\1=[REDACTED]",text)
