"""Room model."""
from sqlalchemy import Column, String, Integer, ForeignKey, Boolean

from app.models.base import BaseModel


class Room(BaseModel):
    """Room (classroom/lab) model."""

    __tablename__ = "rooms"

    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    floor = Column(Integer, default=1, nullable=False)
    capacity = Column(Integer, default=50, nullable=False)
    room_type = Column(String(50), default="classroom", nullable=False)
    has_projector = Column(Boolean, default=True, nullable=False)
    has_whiteboard = Column(Boolean, default=True, nullable=False)
    has_ac = Column(Boolean, default=True, nullable=False)
    is_lab = Column(Boolean, default=False, nullable=False)
    lab_type = Column(String(100), nullable=True)

    def __repr__(self):
        return f"<Room {self.code}>"
