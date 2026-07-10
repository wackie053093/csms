"""Program model."""
from sqlalchemy import Column, String, Text, Integer

from app.models.base import BaseModel


class Program(BaseModel):
    """Academic Program model."""

    __tablename__ = "programs"

    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    department = Column(String(100), nullable=True)
    duration_years = Column(Integer, default=4, nullable=False)
    credits_required = Column(Integer, default=120, nullable=False)

    def __repr__(self):
        return f"<Program {self.code}>"
