"""Background tasks for data refresh."""

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from app.db.importers.ottawa_washrooms import import_ottawa_washrooms
from app.models.place import Place
from app.tasks.celery_app import celery_app


@celery_app.task
def refresh_sources() -> dict[str, int]:
    """Nightly task to refresh data sources.

    - Re-import washrooms from Open Ottawa
    - Re-verify stale records (older than 30 days)

    Returns:
        Dictionary with refresh statistics
    """
    db = SessionLocal()
    try:
        stats = {"washrooms_imported": 0, "places_verified": 0}

        # Re-import washrooms
        try:
            washroom_count = import_ottawa_washrooms(db)
            stats["washrooms_imported"] = washroom_count
        except Exception:
            # TODO: Add proper logging
            pass

        # Re-verify stale records (older than 30 days)
        stale_date = datetime.utcnow() - timedelta(days=30)
        stale_places = (
            db.query(Place)
            .filter(
                (Place.verified_at.is_(None))
                | (Place.verified_at < stale_date)
            )
            .all()
        )

        # TODO: Implement verification logic
        # For now, just count them
        stats["places_verified"] = len(stale_places)

        return stats

    finally:
        db.close()
