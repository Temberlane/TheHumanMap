"""Provider update schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CapacityUpdate(BaseModel):
    """Capacity update from provider."""

    place_id: UUID
    metric: str
    value: float
    until: datetime | None = None


class ProviderUpdateRequest(BaseModel):
    """Provider update request."""

    place_id: UUID
    capacities: list[CapacityUpdate] | None = None
    notes: str | None = None


class ProviderUpdateResponse(BaseModel):
    """Provider update response."""

    status: str = "success"
    message: str
