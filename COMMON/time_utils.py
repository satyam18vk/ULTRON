"""Date and time utilities for ULTRON."""

from datetime import datetime, timezone


def current_utc_time():
    return datetime.now(timezone.utc)


def current_local_time():
    return datetime.now().astimezone()


def format_timestamp(value):
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Timestamp must include timezone information.")
    return value.isoformat()


def current_date_string():
    return current_local_time().date().isoformat()
