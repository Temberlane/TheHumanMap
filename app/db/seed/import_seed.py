"""Import seed data from CSV."""

import csv
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from geoalchemy2 import WKTElement
from sqlalchemy.orm import Session

from app.models.place import Place, PlaceType


def import_seed_data(session: Session) -> int:
    """Import seed data from CSV file.

    Args:
        session: Database session

    Returns:
        Number of places imported
    """
    csv_path = Path(__file__).parent / "ottawa_seed.csv"

    if not csv_path.exists():
        raise FileNotFoundError(f"Seed CSV not found: {csv_path}")

    count = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Parse eligibility tags
            tags_str = row.get("eligibility_tags", "").strip()
            if tags_str:
                eligibility_tags = [tag.strip() for tag in tags_str.split(",")]
            else:
                eligibility_tags = []

            # Parse verified_at
            verified_at = None
            if row.get("verified_at"):
                try:
                    verified_at = datetime.fromisoformat(row["verified_at"])
                except ValueError:
                    pass

            # Create place
            place = Place(
                id=uuid4(),
                name=row["name"],
                type=PlaceType(row["type"]),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                geom=WKTElement(
                    f"POINT({row['longitude']} {row['latitude']})",
                    srid=4326,
                ),
                address=row.get("address"),
                city=row.get("city", "Ottawa"),
                province=row.get("province", "ON"),
                postal_code=row.get("postal_code"),
                eligibility_tags=eligibility_tags,
                notes=row.get("notes"),
                source=row.get("source"),
                verified_at=verified_at,
                verified_by=row.get("verified_by"),
            )

            session.add(place)
            count += 1

    session.commit()
    return count


if __name__ == "__main__":
    from app.db.base import SessionLocal

    db = SessionLocal()
    try:
        count = import_seed_data(db)
        print(f"Imported {count} places")
    finally:
        db.close()
