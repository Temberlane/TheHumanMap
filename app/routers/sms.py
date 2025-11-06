"""SMS webhook router for Twilio."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.deps import get_db
from app.i18n.strings import get_string
from app.nlu.keyword_intent import parse_intent
from app.schemas.sms import SMSResponse, TwilioSMSRequest
from app.services.distance import find_nearby_places
from app.services.formatting import format_places_sms
from app.services.geocode import geocode_address
from app.services.hours import is_open_now
from app.services.ranking import rank_places

router = APIRouter()


@router.post("/webhooks/sms", response_model=SMSResponse)
async def handle_sms(
    request: TwilioSMSRequest,
    db: Annotated[Session, Depends(get_db)],
) -> SMSResponse:
    """Handle incoming SMS from Twilio.

    Args:
        request: Twilio SMS webhook request
        db: Database session

    Returns:
        SMS response
    """
    try:
        # Parse intent from message
        intent = parse_intent(request.Body)

        # If no address provided, ask for it
        if not intent.address:
            return SMSResponse(message=get_string("sms_ask_location"))

        # Geocode the address
        geocode_result = geocode_address(intent.address)
        if not geocode_result:
            return SMSResponse(message=get_string("sms_no_results"))

        # Map need to place type
        place_type_map = {
            "BATHROOM": "washroom",
            "SHOWER": "shower",
            "SHELTER": "shelter",
            "DROP_IN": "drop_in",
            "FOOD": "food",
        }
        place_type = place_type_map.get(intent.need) if intent.need else None

        # Find nearby places
        places = find_nearby_places(
            db,
            geocode_result.latitude,
            geocode_result.longitude,
            radius_km=5.0,
            place_type=place_type,
        )

        # If no results, try expanding radius
        if not places:
            places = find_nearby_places(
                db,
                geocode_result.latitude,
                geocode_result.longitude,
                radius_km=10.0,
                place_type=place_type,
            )

        if not places:
            message = get_string("sms_no_results")
            if place_type == "shelter":
                message += " " + get_string("sms_shelter_note")
            return SMSResponse(message=message)

        # Rank places
        ranked = rank_places(
            db,
            places,
            geocode_result.latitude,
            geocode_result.longitude,
            filters=intent.filters,
        )

        # Get distances and open status
        from app.services.distance import calculate_distance_km

        distances: dict[str, float] = {}
        open_status: dict[str, bool] = {}
        for place, _score in ranked:
            distances[str(place.id)] = calculate_distance_km(
                db,
                place,
                geocode_result.latitude,
                geocode_result.longitude,
            )
            open_status[str(place.id)] = is_open_now(db, place)

        # Format response
        message = format_places_sms(ranked, distances, open_status)

        # Add shelter note if applicable
        if place_type == "shelter":
            message += "\n" + get_string("sms_shelter_note")

        return SMSResponse(message=message)

    except Exception as e:
        # TODO: Add proper logging
        return SMSResponse(
            message=get_string("sms_error"),
            status="error",
        )
