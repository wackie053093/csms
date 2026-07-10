"""Course model."""
from sqlalchemy import Column, String, Text, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Course(BaseModel):
    """Course model."""

    __tablename__ = "courses"

    code = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    credits = Column(Integer, default=3, nullable=False)
    hours_per_week = Column(Integer, default=3, nullable=False)
    program_id = Column(Integer, ForeignKey("programs.id"), nullable=False)
    is_lab = Column(Integer, default=0, nullable=False)

    def __repr__(self):
        return f"<Course {self.code}>"
