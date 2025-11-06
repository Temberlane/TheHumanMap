"""Timezone utilities for Ottawa."""

from datetime import datetime

import pytz

# Ottawa timezone
OTTAWA_TZ = pytz.timezone("America/Toronto")


def get_ottawa_now() -> datetime:
    """Get current datetime in Ottawa timezone.

    Returns:
        Current datetime in Ottawa timezone
    """
    return datetime.now(OTTAWA_TZ)


def to_ottawa_time(dt: datetime) -> datetime:
    """Convert a datetime to Ottawa timezone.

    Args:
        dt: Datetime to convert

    Returns:
        Datetime in Ottawa timezone
    """
    if dt.tzinfo is None:
        # Assume UTC if no timezone info
        dt = pytz.utc.localize(dt)

    return dt.astimezone(OTTAWA_TZ)
