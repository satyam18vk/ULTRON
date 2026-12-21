"""Structured connectivity status for ULTRON."""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone


@dataclass
class ConnectivityStatus:
    internet_available: bool = False
    online_provider_configured: bool = False
    online_provider_available: bool = False
    offline_model_available: bool = False
    operating_mode: str = "OFFLINE"
    routing_policy: str = "OFFLINE"
    is_checking: bool = False
    last_checked: str = None
    last_error: str = None
    details: dict = field(default_factory=dict)

    def update_checked_time(self):
        self.last_checked = datetime.now(timezone.utc).isoformat()

    def to_dict(self):
        return asdict(self)
