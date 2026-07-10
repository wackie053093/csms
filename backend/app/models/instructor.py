"""Instructor model."""
from sqlalchemy import Column, ForeignKey, Integer, String, Text, Float
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Instructor(BaseModel):
    """Instructor model."""

    __tablename__ = "instructors"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    employee_id = Column(String(50), unique=True, nullable=False)
    department = Column(String(100), nullable=True)
    specialization = Column(String(255), nullable=True)
    qualification = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    max_hours_per_week = Column(Integer, default=20, nullable=False)
    current_load = Column(Integer, default=0, nullable=False)
    availability_percentage = Column(Float, default=100.0, nullable=False)

    def __repr__(self):
        return f"<Instructor {self.employee_id}>"
