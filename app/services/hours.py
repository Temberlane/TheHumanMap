"""Hours and availability service."""

from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.models.hours import HourException, Hours
from app.models.place import Place
from app.utils.timezones import get_ottawa_now


def is_open_now(session: Session, place: Place) -> bool:
    """Check if a place is currently open.

    Args:
        session: Database session
        place: Place to check

    Returns:
        True if the place is currently open, False otherwise
    """
    now = get_ottawa_now()
    current_date = now.date()
    current_time = now.time()
    day_name = current_date.strftime("%A").lower()

    # Check for exceptions first (holidays, special closures)
    exception = (
        session.query(HourException)
        .filter(
            HourException.place_id == place.id,
            HourException.date == current_date,
        )
        .first()
    )

    if exception:
        # If exception exists, use it
        if exception.open_time is None or exception.close_time is None:
            return False  # Closed for this exception
        return exception.open_time <= current_time <= exception.close_time

    # Check regular hours
    regular_hours = (
        session.query(Hours)
        .filter(
            Hours.place_id == place.id,
            Hours.day_of_week == day_name,
        )
        .first()
    )

    if not regular_hours:
        return False  # No hours defined for this day

    return regular_hours.open_time <= current_time <= regular_hours.close_time


def next_opening(session: Session, place: Place) -> datetime | None:
    """Get the next opening time for a place.

    Args:
        session: Database session
        place: Place to check

    Returns:
        Next opening datetime, or None if no hours defined
    """
    now = get_ottawa_now()
    current_date = now.date()
    current_time = now.time()

    # Check all regular hours
    all_hours = (
        session.query(Hours)
        .filter(Hours.place_id == place.id)
        .order_by(Hours.day_of_week)
        .all()
    )

    if not all_hours:
        return None

    # Day name to day number mapping
    day_map = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6,
    }

    # Check today and next 7 days
    for day_offset in range(8):
        check_date = current_date + timedelta(days=day_offset)
        day_name = check_date.strftime("%A").lower()
        day_num = day_map[day_name]

        # Check for exceptions
        exception = (
            session.query(HourException)
            .filter(
                HourException.place_id == place.id,
                HourException.date == check_date,
            )
            .first()
        )

        if exception:
            if exception.open_time is not None:
                opening_time = datetime.combine(check_date, exception.open_time)
                if day_offset == 0:
                    # Today - check if it's in the future
                    if opening_time > now:
                        return opening_time
                else:
                    # Future day
                    return opening_time
            continue  # Closed on this exception day

        # Check regular hours
        regular_hours = next(
            (h for h in all_hours if h.day_of_week == day_name),
            None,
        )

        if regular_hours:
            opening_time = datetime.combine(check_date, regular_hours.open_time)
            if day_offset == 0:
                # Today - check if it's in the future or if we're before closing
                if opening_time > now or current_time < regular_hours.close_time:
                    return opening_time
            else:
                # Future day
                return opening_time

    return None  # No opening found in next 7 days
