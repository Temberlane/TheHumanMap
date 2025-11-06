"""Pytest configuration and fixtures."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.place import Place, PlaceType
from app.models.hours import Hours
from uuid import uuid4
from datetime import time

# Note: For full PostGIS testing, use PostgreSQL
# For unit tests that don't require spatial queries, SQLite is sufficient
# Test database URL (in-memory SQLite for unit tests)
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture
def sample_place(db_session):
    """Create a sample place for testing."""
    # Note: For full PostGIS support, use PostgreSQL in tests
    # This is a simplified version for SQLite compatibility
    try:
        from geoalchemy2 import WKTElement

        geom = WKTElement("POINT(-75.6972 45.4215)", srid=4326)
    except Exception:
        # Fallback for SQLite (no PostGIS)
        geom = None

    place = Place(
        id=uuid4(),
        name="Test Shelter",
        type=PlaceType.SHELTER,
        latitude=45.4215,
        longitude=-75.6972,
        geom=geom,
        address="123 Test Street",
        city="Ottawa",
        province="ON",
        eligibility_tags=["shelter", "no_id"],
        source="test",
    )
    db_session.add(place)
    db_session.commit()
    db_session.refresh(place)
    return place


@pytest.fixture
def sample_place_with_hours(db_session, sample_place):
    """Create a sample place with hours."""
    hours = Hours(
        place_id=sample_place.id,
        day_of_week="monday",
        open_time=time(9, 0),
        close_time=time(17, 0),
    )
    db_session.add(hours)
    db_session.commit()
    return sample_place


@pytest.fixture
def twilio_sms_payload():
    """Sample Twilio SMS webhook payload."""
    return {
        "MessageSid": "SM1234567890",
        "AccountSid": "AC1234567890",
        "From": "+1234567890",
        "To": "+0987654321",
        "Body": "I'm at 180 Laurier Avenue East - where's the nearest washroom?",
        "NumMedia": "0",
    }


@pytest.fixture
def twilio_voice_payload():
    """Sample Twilio Voice webhook payload."""
    return {
        "CallSid": "CA1234567890",
        "AccountSid": "AC1234567890",
        "From": "+1234567890",
        "To": "+0987654321",
        "CallStatus": "in-progress",
        "Digits": None,
        "SpeechResult": None,
    }
