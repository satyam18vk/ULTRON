"""Shared data models for ULTRON."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional


def utc_now():
    return datetime.now(timezone.utc)


@dataclass
class Message:
    role: str
    content: str
    timestamp: datetime = field(default_factory=utc_now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AIResponse:
    text: str
    provider: str = "none"
    model: str = "none"
    success: bool = True
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SystemStatus:
    platform: str
    ai_mode: str
    internet_available: bool = False
    ready: bool = False
    details: Dict[str, Any] = field(default_factory=dict)
