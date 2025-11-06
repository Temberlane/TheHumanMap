"""Places query router."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.deps import get_db
from app.schemas.place import PlaceQuery, PlaceResponse
from app.services.distance import calculate_distance_km, find_nearby_places
from app.services.hours import is_open_now

router = APIRouter()


@router.get("/places/nearby", response_model=list[PlaceResponse])
async def get_nearby_places(
    latitude: float = Query(..., description="Latitude"),
    longitude: float = Query(..., description="Longitude"),
    radius_km: float = Query(5.0, description="Search radius in kilometers"),
    place_type: str | None = Query(None, description="Place type filter"),
    db: Annotated[Session, Depends(get_db)] = Depends(get_db),
) -> list[PlaceResponse]:
    """Get nearby places (debug endpoint).

    Args:
        latitude: Center latitude
        longitude: Center longitude
        radius_km: Search radius
        place_type: Optional place type filter
        db: Database session

    Returns:
        List of nearby places
    """
    places = find_nearby_places(
        db,
        latitude,
        longitude,
        radius_km=radius_km,
        place_type=place_type,
    )

    results = []
    for place in places:
        distance = calculate_distance_km(db, place, latitude, longitude)
        is_open = is_open_now(db, place)

        results.append(
            PlaceResponse(
                id=place.id,
                name=place.name,
                type=place.type.value,
                latitude=place.latitude,
                longitude=place.longitude,
                address=place.address,
                city=place.city,
                distance_km=distance,
                is_open=is_open,
            )
        )

    return results


@router.post("/admin/import/ottawa-washrooms")
async def import_ottawa_washrooms(
    db: Annotated[Session, Depends(get_db)] = Depends(get_db),
) -> dict[str, str]:
    """Import Ottawa washrooms from Open Ottawa data.

    Args:
        db: Database session

    Returns:
        Import status
    """
    # TODO: Implement import from Open Ottawa
    # This will be implemented in the importer module
    from app.db.importers.ottawa_washrooms import import_ottawa_washrooms

    count = import_ottawa_washrooms(db)
    return {"status": "success", "imported": str(count)}
