"""Timezone-aware date and time helpers."""
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
def now_local(): return datetime.now().astimezone().isoformat()
def now_utc(): return datetime.now(timezone.utc).isoformat()
def in_timezone(name):
    try:return datetime.now(ZoneInfo(name)).isoformat()
    except (ZoneInfoNotFoundError,ValueError) as e: raise ValueError("unknown timezone") from e
def parse_datetime(value):
    if not isinstance(value,str):raise ValueError("datetime must be text")
    try:return datetime.fromisoformat(value)
    except ValueError as e:raise ValueError("invalid ISO datetime") from e
def add_seconds(value,seconds):
    if isinstance(seconds,bool) or not isinstance(seconds,(int,float)):raise ValueError("seconds must be numeric")
    return parse_datetime(value)+timedelta(seconds=seconds)
