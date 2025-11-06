"""Hours models for place operating hours."""

import enum
from datetime import date, time
from uuid import UUID, uuid4

from sqlalchemy import Column, Date, ForeignKey, String, Time
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class DayOfWeek(str, enum.Enum):
    """Day of week enumeration."""

    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"


class Hours(Base):
    """Regular operating hours for a place."""

    __tablename__ = "hours"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    place_id = Column(PG_UUID(as_uuid=True), ForeignKey("places.id"), nullable=False)
    day_of_week = Column(String(20), nullable=False)  # Using DayOfWeek enum values
    open_time = Column(Time, nullable=False)
    close_time = Column(Time, nullable=False)

    # Relationships
    place = relationship("Place", back_populates="hours")

    def __repr__(self) -> str:
        return f"<Hours(place_id={self.place_id}, day={self.day_of_week}, {self.open_time}-{self.close_time})>"


class HourException(Base):
    """Exception hours for specific dates (holidays, special events, etc.)."""

    __tablename__ = "hour_exceptions"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    place_id = Column(PG_UUID(as_uuid=True), ForeignKey("places.id"), nullable=False)
    date = Column(Date, nullable=False)
    open_time = Column(Time, nullable=True)  # None means closed
    close_time = Column(Time, nullable=True)
    note = Column(String(255))

    # Relationships
    place = relationship("Place", back_populates="hour_exceptions")

    def __repr__(self) -> str:
        return f"<HourException(place_id={self.place_id}, date={self.date}, {self.open_time}-{self.close_time})>"
