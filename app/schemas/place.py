"""Place query schemas."""

from uuid import UUID

from pydantic import BaseModel


class PlaceQuery(BaseModel):
    """Place query parameters."""

    latitude: float
    longitude: float
    radius_km: float = 5.0
    place_type: str | None = None


class PlaceResponse(BaseModel):
    """Place response."""

    id: UUID
    name: str
    type: str
    latitude: float
    longitude: float
    address: str | None
    city: str | None
    distance_km: float
    is_open: bool
