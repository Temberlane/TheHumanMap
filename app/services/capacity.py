"""Capacity management service."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.models.capacity import Capacity
from app.models.place import Place


def get_current_capacity(
    session: Session,
    place: Place,
    metric: str = "beds",
) -> float | None:
    """Get the current capacity for a place.

    Args:
        session: Database session
        place: Place to query
        metric: Capacity metric (e.g., "beds", "spots", "available")

    Returns:
        Current capacity value, or None if not available
    """
    capacity = (
        session.query(Capacity)
        .filter(
            Capacity.place_id == place.id,
            Capacity.metric == metric,
        )
        .filter(
            (Capacity.until.is_(None)) | (Capacity.until > datetime.utcnow())
        )
        .order_by(Capacity.updated_at.desc())
        .first()
    )

    return capacity.value if capacity else None


def update_capacity(
    session: Session,
    place_id: str,
    metric: str,
    value: float,
    until: datetime | None = None,
    updated_by: str | None = None,
) -> Capacity:
    """Update capacity for a place.

    Args:
        session: Database session
        place_id: Place UUID
        metric: Capacity metric
        value: Capacity value
        until: Optional expiration datetime
        updated_by: Optional identifier of who updated this

    Returns:
        Created Capacity object
    """
    capacity = Capacity(
        place_id=place_id,
        metric=metric,
        value=value,
        until=until,
        updated_by=updated_by,
        updated_at=datetime.utcnow(),
    )

    session.add(capacity)
    session.commit()
    session.refresh(capacity)

    return capacity
