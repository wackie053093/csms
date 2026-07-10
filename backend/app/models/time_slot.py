"""Time slot model."""
from sqlalchemy import Column, String, Time, Integer, Boolean

from app.models.base import BaseModel


class TimeSlot(BaseModel):
    """Time slot model."""

    __tablename__ = "time_slots"

    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 0-6 (Mon-Sun)
    is_break = Column(Boolean, default=False, nullable=False)
    break_name = Column(String(100), nullable=True)
    is_available = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<TimeSlot {self.start_time}-{self.end_time}>"
