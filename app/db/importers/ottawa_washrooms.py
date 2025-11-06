"""Importer for Open Ottawa washroom data."""

import json
from typing import Any
from uuid import uuid4

from geoalchemy2 import WKTElement
from sqlalchemy.orm import Session

from app.models.place import Place, PlaceType


def import_ottawa_washrooms(
    session: Session,
    data: list[dict[str, Any]] | None = None,
) -> int:
    """Import washrooms from Open Ottawa data.

    Args:
        session: Database session
        data: Optional JSON data (if None, will need to fetch from API)

    Returns:
        Number of washrooms imported
    """
    # TODO: Implement fetching from Open Ottawa API
    # For now, this is a placeholder that accepts data directly

    if data is None:
        # TODO: Fetch from Open Ottawa API
        # Example: https://open.ottawa.ca/datasets/washrooms
        data = []

    count = 0

    for item in data:
        # Extract coordinates (adjust based on actual API format)
        lat = item.get("latitude") or item.get("lat")
        lon = item.get("longitude") or item.get("lon") or item.get("lng")

        if not lat or not lon:
            continue

        # Create place
        place = Place(
            id=uuid4(),
            name=item.get("name", "Public Washroom"),
            type=PlaceType.WASHROOM,
            latitude=float(lat),
            longitude=float(lon),
            geom=WKTElement(f"POINT({lon} {lat})", srid=4326),
            address=item.get("address"),
            city="Ottawa",
            province="ON",
            eligibility_tags=["washroom"],
            source="Open Ottawa",
        )

        session.add(place)
        count += 1

    session.commit()
    return count


def import_from_json_file(session: Session, file_path: str) -> int:
    """Import washrooms from a JSON file.

    Args:
        session: Database session
        file_path: Path to JSON file

    Returns:
        Number of washrooms imported
    """
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return import_ottawa_washrooms(session, data)


if __name__ == "__main__":
    import sys

    from app.db.base import SessionLocal

    db = SessionLocal()
    try:
        if len(sys.argv) > 1:
            count = import_from_json_file(db, sys.argv[1])
        else:
            count = import_ottawa_washrooms(db)
        print(f"Imported {count} washrooms")
    finally:
        db.close()
