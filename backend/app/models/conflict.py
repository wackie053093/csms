"""Conflict model."""
from sqlalchemy import Column, String, Integer, ForeignKey, Enum, Text
import enum

from app.models.base import BaseModel


class ConflictType(str, enum.Enum):
    """Conflict types."""

    INSTRUCTOR_OVERLAP = "instructor_overlap"
    ROOM_OVERLAP = "room_overlap"
    SECTION_OVERLAP = "section_overlap"
    INSTRUCTOR_OVERLOAD = "instructor_overload"
    ROOM_CAPACITY = "room_capacity"
    OTHER = "other"


class Conflict(BaseModel):
    """Conflict model."""

    __tablename__ = "conflicts"

    schedule_id = Column(Integer, ForeignKey("schedules.id"), nullable=False)
    conflict_type = Column(Enum(ConflictType), nullable=False)
    description = Column(Text, nullable=True)
    resolution_suggestion = Column(Text, nullable=True)
    is_resolved = Column(Integer, default=0, nullable=False)

    def __repr__(self):
        return f"<Conflict {self.conflict_type}>"
