"""Semester model."""
from sqlalchemy import Column, String, Date, Integer, Boolean

from app.models.base import BaseModel


class Semester(BaseModel):
    """Semester model."""

    __tablename__ = "semesters"

    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    school_year = Column(String(50), nullable=False)
    semester_number = Column(Integer, nullable=False)  # 1 or 2
    is_active = Column(Boolean, default=False, nullable=False)

    def __repr__(self):
        return f"<Semester {self.code}>"
