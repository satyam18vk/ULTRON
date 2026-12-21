"""Redacted security event logging; credential values are never accepted."""
import logging

_SENSITIVE_KEYS = (
    "pin",
    "password",
    "secret",
    "token",
    "credential",
    "verifier",
    "key",
    "hash",
    "salt",
    "transcript",
    "message",
    "conversation",
)


def _sanitize_value(value):
    if isinstance(value, dict):
        sanitized = {}
        for k, v in value.items():
            key_str = str(k)
            if any(x in key_str.lower() for x in _SENSITIVE_KEYS):
                continue
            sanitized[key_str[:40]] = _sanitize_value(v)
        return sanitized
    if isinstance(value, (list, tuple)):
        return [_sanitize_value(item) for item in value]
    if isinstance(value, str):
        return value[:80]
    return value


class AuditLogger:
    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger("ULTRON.security")

    def record(self, event, *, actor="system", outcome="info", details=None):
        safe = _sanitize_value(details or {}) if isinstance(details, dict) else {}
        self.logger.info(
            "security_event=%s actor=%s outcome=%s details=%r",
            str(event)[:80],
            str(actor)[:40],
            str(outcome)[:20],
            safe,
        )
