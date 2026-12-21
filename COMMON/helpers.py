"""General helper functions for ULTRON."""

import re

from COMMON.exceptions import ValidationError


def clean_text(value):
    if not isinstance(value, str):
        raise ValidationError("Text input must be a string.")
    return " ".join(value.strip().split())


def normalize_language(language):
    if not language:
        return "en"
    language = str(language).strip().lower()
    if language.startswith("hi"):
        return "hi"
    return "en"


def safe_filename(value, max_length=80):
    value = str(value).strip()
    value = re.sub(r"[^A-Za-z0-9_-]+", "_", value)
    value = value.strip("_-")
    return (value or "file")[:max_length]


def truncate_text(text, max_length=500):
    text = str(text)
    if max_length < 0:
        raise ValueError("max_length cannot be negative.")
    if len(text) <= max_length:
        return text
    if max_length <= 3:
        return "." * max_length
    return text[:max_length - 3] + "..."
