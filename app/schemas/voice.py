"""Voice webhook schemas."""

from pydantic import BaseModel, Field


class TwilioVoiceRequest(BaseModel):
    """Twilio Voice webhook request."""

    CallSid: str
    AccountSid: str
    From: str = Field(..., alias="From")
    To: str
    CallStatus: str
    Digits: str | None = None
    SpeechResult: str | None = None

    class Config:
        populate_by_name = True
