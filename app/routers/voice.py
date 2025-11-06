"""Voice webhook router for Twilio TwiML IVR."""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from sqlalchemy.orm import Session
from twilio.twiml.voice_response import Gather, VoiceResponse

from app.deps import get_db
from app.i18n.strings import get_string
from app.nlu.keyword_intent import parse_intent
from app.schemas.voice import TwilioVoiceRequest
from app.services.distance import find_nearby_places
from app.services.geocode import geocode_address

router = APIRouter()


@router.post("/webhooks/voice")
async def handle_voice(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    CallSid: str = Form(...),
    From: str = Form(...),
    To: str = Form(...),
    CallStatus: str = Form(...),
    Digits: str | None = Form(None),
    SpeechResult: str | None = Form(None),
) -> str:
    """Handle incoming voice call from Twilio.

    Args:
        request: FastAPI request
        db: Database session
        CallSid: Twilio call SID
        From: Caller phone number
        To: Called phone number
        CallStatus: Call status
        Digits: DTMF digits pressed
        SpeechResult: Speech recognition result

    Returns:
        TwiML XML response
    """
    response = VoiceResponse()

    try:
        # Get the current step from query params or session
        step = request.query_params.get("step", "greeting")

        if step == "greeting":
            # Initial greeting
            response.say(get_string("voice_greeting"), voice="alice", language="en-US")
            response.say(get_string("voice_ask_location"), voice="alice", language="en-US")

            # Gather speech input
            gather = Gather(
                input="speech",
                action="/webhooks/voice?step=process",
                method="POST",
                speech_timeout="auto",
            )
            response.append(gather)

            # Fallback if no input
            response.say(
                get_string("voice_error"),
                voice="alice",
                language="en-US",
            )
            response.hangup()

        elif step == "process":
            # Process the speech input
            address = SpeechResult or ""

            if not address:
                response.say(
                    get_string("voice_ask_location"),
                    voice="alice",
                    language="en-US",
                )
                gather = Gather(
                    input="speech",
                    action="/webhooks/voice?step=process",
                    method="POST",
                    speech_timeout="auto",
                )
                response.append(gather)
                return str(response)

            # Parse intent
            intent = parse_intent(address)

            if not intent.address:
                response.say(
                    get_string("voice_ask_location"),
                    voice="alice",
                    language="en-US",
                )
                gather = Gather(
                    input="speech",
                    action="/webhooks/voice?step=process",
                    method="POST",
                    speech_timeout="auto",
                )
                response.append(gather)
                return str(response)

            # Geocode
            geocode_result = geocode_address(intent.address)
            if not geocode_result:
                response.say(get_string("voice_no_results"), voice="alice", language="en-US")
                response.hangup()
                return str(response)

            # Find places
            place_type_map = {
                "BATHROOM": "washroom",
                "SHOWER": "shower",
                "SHELTER": "shelter",
                "DROP_IN": "drop_in",
                "FOOD": "food",
            }
            place_type = place_type_map.get(intent.need) if intent.need else None

            places = find_nearby_places(
                db,
                geocode_result.latitude,
                geocode_result.longitude,
                radius_km=5.0,
                place_type=place_type,
            )

            if not places:
                response.say(get_string("voice_no_results"), voice="alice", language="en-US")
                response.hangup()
                return str(response)

            # Offer to send SMS
            response.say(
                get_string("voice_results", count=len(places)),
                voice="alice",
                language="en-US",
            )
            response.say(
                get_string("voice_sms_offer"),
                voice="alice",
                language="en-US",
            )

            # Gather yes/no response
            gather = Gather(
                input="dtmf speech",
                action="/webhooks/voice?step=send_sms",
                method="POST",
                num_digits=1,
            )
            gather.say("Press 1 for yes, 2 for no.", voice="alice", language="en-US")
            response.append(gather)

            # Fallback
            response.say(get_string("voice_goodbye"), voice="alice", language="en-US")
            response.hangup()

        elif step == "send_sms":
            # Send SMS with results
            # TODO: Implement SMS sending via Twilio
            response.say(
                "I'll send you a text message with the details. Goodbye.",
                voice="alice",
                language="en-US",
            )
            response.hangup()

        else:
            response.say(get_string("voice_error"), voice="alice", language="en-US")
            response.hangup()

    except Exception:
        # TODO: Add proper logging
        response.say(get_string("voice_error"), voice="alice", language="en-US")
        response.hangup()

    return str(response)
