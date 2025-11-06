"""Place model for storing location information."""

import enum
from datetime import datetime
from uuid import UUID, uuid4

from geoalchemy2 import Geography
from sqlalchemy import (
    ARRAY,
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class PlaceType(str, enum.Enum):
    """Place type enumeration."""

    SHELTER = "shelter"
    WASHROOM = "washroom"
    SHOWER = "shower"
    DROP_IN = "drop_in"
    FOOD = "food"
    OTHER = "other"


class Place(Base):
    """Place model representing a physical location."""

    __tablename__ = "places"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False)
    type = Column(Enum(PlaceType), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    geom = Column(
        Geography(geometry_type="POINT", srid=4326),
        nullable=False,
    )
    address = Column(String(255))
    city = Column(String(100), default="Ottawa")
    province = Column(String(50), default="ON")
    postal_code = Column(String(10))
    eligibility_tags = Column(ARRAY(String), default=list)
    notes = Column(Text)
    source = Column(String(255))
    verified_at = Column(DateTime(timezone=True))
    verified_by = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    hours = relationship("Hours", back_populates="place", cascade="all, delete-orphan")
    hour_exceptions = relationship(
        "HourException",
        back_populates="place",
        cascade="all, delete-orphan",
    )
    capacities = relationship(
        "Capacity",
        back_populates="place",
        cascade="all, delete-orphan",
    )
    verifications = relationship(
        "Verification",
        back_populates="place",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Place(id={self.id}, name={self.name}, type={self.type})>"
