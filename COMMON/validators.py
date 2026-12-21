"""Input validation utilities for ULTRON."""

import re

from COMMON.constants import SUPPORTED_LANGUAGES
from COMMON.exceptions import ValidationError


def require_non_empty(value, field_name="value"):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("{} cannot be empty.".format(field_name))
    return value.strip()


def validate_language_code(value):
    value = require_non_empty(value, "language")
    value = value.lower()
    if value not in SUPPORTED_LANGUAGES:
        raise ValidationError("Language must be en or hi.")
    return value


def validate_ai_mode(value):
    value = require_non_empty(value, "AI mode").lower()
    if value not in ("auto", "online", "offline"):
        raise ValidationError("AI mode must be auto, online, or offline.")
    return value


def validate_identifier(value):
    value = require_non_empty(value, "identifier")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value):
        raise ValidationError("Invalid identifier.")
    return value
