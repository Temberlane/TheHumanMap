"""Distance calculation utilities using PostGIS."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.place import Place


def calculate_distance_km(
    session: Session,
    place: Place,
    latitude: float,
    longitude: float,
) -> float:
    """Calculate distance in kilometers between a place and a point using PostGIS.

    Args:
        session: Database session
        place: Place object with geom field
        latitude: Target latitude
        longitude: Target longitude

    Returns:
        Distance in kilometers
    """
    # Create a point from the target coordinates
    point = func.ST_MakePoint(longitude, latitude)
    point_srid = func.ST_SetSRID(point, 4326)

    # Calculate distance using ST_Distance
    # Note: For Geography type, ST_Distance returns meters
    # We cast both to geography for accurate distance calculation
    distance_expr = func.ST_Distance(
        func.cast(place.geom, func.text("geography")),
        func.cast(point_srid, func.text("geography")),
    )

    distance_m = session.scalar(distance_expr)

    # Convert meters to kilometers
    return (distance_m / 1000.0) if distance_m else 0.0


def find_nearby_places(
    session: Session,
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,
    place_type: str | None = None,
) -> list[Place]:
    """Find places within a radius using PostGIS spatial queries.

    Args:
        session: Database session
        latitude: Center latitude
        longitude: Center longitude
        radius_km: Search radius in kilometers (default: 5.0)
        place_type: Optional place type filter

    Returns:
        List of Place objects within the radius
    """
    # Create a point from the search coordinates
    point = func.ST_MakePoint(longitude, latitude)
    point_srid = func.ST_SetSRID(point, 4326)
    radius_m = radius_km * 1000  # Convert km to meters

    # Build query using ST_DWithin with Geography casting
    # Cast both geometries to geography for accurate distance
    query = session.query(Place).filter(
        func.ST_DWithin(
            func.cast(Place.geom, func.text("geography")),
            func.cast(point_srid, func.text("geography")),
            radius_m,
        )
    )

    # Apply type filter if provided
    if place_type:
        from app.models.place import PlaceType

        query = query.filter(Place.type == PlaceType(place_type))

    return query.all()
