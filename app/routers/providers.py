"""Provider update router."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.deps import get_api_key, get_db
from app.schemas.provider import ProviderUpdateRequest, ProviderUpdateResponse
from app.services.capacity import update_capacity

router = APIRouter()


@router.post("/providers/update", response_model=ProviderUpdateResponse)
async def provider_update(
    request: ProviderUpdateRequest,
    db: Annotated[Session, Depends(get_db)],
    _api_key: Annotated[str, Depends(get_api_key)],
) -> ProviderUpdateResponse:
    """Handle provider capacity updates.

    Args:
        request: Provider update request
        db: Database session
        _api_key: API key (verified by dependency)

    Returns:
        Provider update response
    """
    try:
        # Update capacities if provided
        if request.capacities:
            for capacity_update in request.capacities:
                update_capacity(
                    db,
                    str(request.place_id),
                    capacity_update.metric,
                    capacity_update.value,
                    capacity_update.until,
                    updated_by="provider",
                )

        return ProviderUpdateResponse(
            status="success",
            message="Capacity updated successfully",
        )

    except Exception as e:
        # TODO: Add proper logging
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating capacity: {str(e)}",
        )
