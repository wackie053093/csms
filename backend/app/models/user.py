"""User model."""
from sqlalchemy import Boolean, Column, Enum, String

from app.db.base import Base
from app.models.base import BaseModel
import enum


class UserRole(str, enum.Enum):
    """User roles."""

    ADMIN = "admin"
    INSTRUCTOR = "instructor"
    STAFF = "staff"
    STUDENT = "student"
    GUEST = "guest"


class User(BaseModel):
    """User model."""

    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.GUEST, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    last_login = Column(String(255), nullable=True)

    def __repr__(self):
        return f"<User {self.email}>"
