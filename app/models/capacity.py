"""Capacity model for tracking place capacity."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Column, DateTime, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Capacity(Base):
    """Capacity information for a place."""

    __tablename__ = "capacities"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    place_id = Column(PG_UUID(as_uuid=True), ForeignKey("places.id"), nullable=False)
    metric = Column(String(50), nullable=False)  # e.g., "beds", "spots", "available"
    value = Column(Float, nullable=False)
    until = Column(DateTime(timezone=True), nullable=True)  # When this capacity expires
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_by = Column(String(100))  # Provider name or system identifier

    # Relationships
    place = relationship("Place", back_populates="capacities")

    def __repr__(self) -> str:
        return f"<Capacity(place_id={self.place_id}, metric={self.metric}, value={self.value})>"
