"""Schedule model."""
from sqlalchemy import Column, String, Integer, ForeignKey, Enum, Date, Time, Boolean
import enum

from app.models.base import BaseModel


class ScheduleStatus(str, enum.Enum):
    """Schedule status."""

    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Schedule(BaseModel):
    """Schedule model."""

    __tablename__ = "schedules"

    code = Column(String(50), unique=True, nullable=False, index=True)
    semester_id = Column(Integer, ForeignKey("semesters.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    instructor_id = Column(Integer, ForeignKey("instructors.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    status = Column(Enum(ScheduleStatus), default=ScheduleStatus.DRAFT, nullable=False)
    has_conflict = Column(Boolean, default=False, nullable=False)

    def __repr__(self):
        return f"<Schedule {self.code}>"
