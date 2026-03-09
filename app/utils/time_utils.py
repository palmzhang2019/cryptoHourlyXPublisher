"""Tokyo timezone and hourly window utilities."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TOKYO = ZoneInfo("Asia/Tokyo")


def get_tokyo_now() -> datetime:
    """Current time in Tokyo timezone."""
    return datetime.now(TOKYO)


def get_current_hour_end() -> datetime:
    """End of current hour in Tokyo (e.g. 14:03 -> 14:00:00)."""
    now = get_tokyo_now()
    return now.replace(minute=0, second=0, microsecond=0)


def get_window_start_end(
    end_time: datetime | None = None,
    hours_back: int = 1,
) -> tuple[datetime, datetime]:
    """
    Return (start_time, end_time) for the analysis window.
    end_time = given or current hour start in Tokyo.
    start_time = end_time - hours_back.
    """
    if end_time is None:
        end_time = get_current_hour_end()
    if end_time.tzinfo is None:
        end_time = end_time.replace(tzinfo=TOKYO)
    start_time = end_time - timedelta(hours=hours_back)
    return start_time, end_time


def to_tokyo(dt: datetime) -> datetime:
    """Ensure datetime is in Tokyo timezone."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=TOKYO)
    return dt.astimezone(TOKYO)


def format_bar_ts(dt: datetime) -> str:
    """ISO format for bar_ts used in store keys (e.g. 2026-03-09T13:00:00+09:00)."""
    dt = to_tokyo(dt)
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + dt.strftime("%z")[:3] + ":" + dt.strftime("%z")[3:]
