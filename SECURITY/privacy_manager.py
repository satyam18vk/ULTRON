"""Redacts common secrets before data reaches logs or memory."""
import re
class PrivacyManager:
    PATTERNS = [(re.compile(r"(?i)\b(api[_-]?key|token|password)\s*[:=]\s*\S+"), r"\1=[REDACTED]"),
                (re.compile(r"\b\d{4,12}\b"), "[REDACTED_NUMBER]")]
    def redact(self, text):
        value = str(text)
        for pattern, replacement in self.PATTERNS: value = pattern.sub(replacement, value)
        return value
    def contains_sensitive_data(self, text):
        s=str(text).lower()
        return any(x in s for x in ("api_key=", "password=", "access_token=", "pin="))
    def sanitize(self, value):
        if isinstance(value, str): return self.redact(value)
        if isinstance(value, dict):
            return {k: ("[REDACTED]" if any(x in str(k).lower() for x in ("pin","password","token","secret","api_key")) else self.sanitize(v)) for k,v in value.items()}
        if isinstance(value, list): return [self.sanitize(v) for v in value]
        return value
