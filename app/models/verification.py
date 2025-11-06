"""Verification model for audit logging."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Verification(Base):
    """Verification audit log for places."""

    __tablename__ = "verifications"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    place_id = Column(PG_UUID(as_uuid=True), ForeignKey("places.id"), nullable=False)
    verified_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    verified_by = Column(String(100), nullable=False)
    notes = Column(Text)
    source = Column(String(255))

    # Relationships
    place = relationship("Place", back_populates="verifications")

    def __repr__(self) -> str:
        return f"<Verification(place_id={self.place_id}, verified_at={self.verified_at}, by={self.verified_by})>"
