"""SMS webhook schemas."""

from pydantic import BaseModel, Field


class TwilioSMSRequest(BaseModel):
    """Twilio SMS webhook request."""

    MessageSid: str
    AccountSid: str
    From: str = Field(..., alias="From")
    To: str
    Body: str
    NumMedia: str = "0"

    class Config:
        populate_by_name = True


class SMSResponse(BaseModel):
    """SMS response."""

    message: str
    status: str = "success"
