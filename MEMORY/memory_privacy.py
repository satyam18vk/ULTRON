"""Privacy checks and sensitive-data filtering for ULTRON memory."""
import re


class MemoryPrivacy:
    SENSITIVE_PATTERNS = [
        re.compile(r"(?i)\b(api[_ -]?key|access[_ -]?token)\s*[:=]\s*\S+"),
        re.compile(r"(?i)\b(password|passwd|secret)\s*[:=]\s*\S+"),
        re.compile(r"(?i)\bpin\s*[:=]\s*\d{4,8}\b"),
        re.compile(r"(?i)\b(?:my\s+)?pin\s+is\s+\d{4,8}\b"),
    ]

    BLOCKED_KEYS = {
        "pin", "spoken_pin", "password", "passwd",
        "api_key", "access_token", "secret", "refresh_token",
        "authentication_token",
    }

    def redact(self, value):
        if not isinstance(value, str):
            return value
        for pattern in self.SENSITIVE_PATTERNS:
            value = pattern.sub("[REDACTED]", value)
        return value

    def contains_sensitive_data(self, value):
        return isinstance(value, str) and any(
            pattern.search(value) for pattern in self.SENSITIVE_PATTERNS
        )

    def is_allowed(self, record):
        if not isinstance(record, dict):
            return False
        if record.get("guest_data"):
            return False
        if not isinstance(record.get("content", ""), str):
            return False
        if self.contains_sensitive_data(record.get("content", "")):
            return False
        return not any(str(key).lower() in self.BLOCKED_KEYS for key in record)

    def sanitize_record(self, record):
        if not isinstance(record, dict):
            raise TypeError("Memory record must be a dictionary.")
        clean = dict(record)
        if not self.is_allowed(clean):
            raise PermissionError("Sensitive or prohibited data cannot be stored.")
        clean["content"] = self.redact(clean.get("content", ""))
        clean["tags"] = [
            self.redact(str(tag)) for tag in clean.get("tags", [])
        ]
        return clean
