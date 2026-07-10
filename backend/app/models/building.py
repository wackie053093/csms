"""Building model."""
from sqlalchemy import Column, String, Text, Integer

from app.models.base import BaseModel


class Building(BaseModel):
    """Building model."""

    __tablename__ = "buildings"

    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    floors = Column(Integer, default=1, nullable=False)
    total_rooms = Column(Integer, default=0, nullable=False)

    def __repr__(self):
        return f"<Building {self.code}>"
