"""Section model."""
from sqlalchemy import Column, String, Integer, ForeignKey

from app.models.base import BaseModel


class Section(BaseModel):
    """Section (class group) model."""

    __tablename__ = "sections"

    code = Column(String(50), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    program_id = Column(Integer, ForeignKey("programs.id"), nullable=False)
    year_level = Column(Integer, nullable=False)
    capacity = Column(Integer, default=50, nullable=False)
    current_enrollment = Column(Integer, default=0, nullable=False)

    def __repr__(self):
        return f"<Section {self.code}>"
