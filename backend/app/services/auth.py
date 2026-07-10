"""Authentication service."""
from typing import Tuple
from sqlalchemy.orm import Session

from app.core.security import PasswordManager, TokenManager
from app.core.exceptions import UnauthorizedError, ValidationError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    """Authentication service."""

    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register(self, user_data: UserCreate) -> User:
        """Register a new user."""
        # Check if user exists
        existing_user = self.user_repo.get_by_email(user_data.email)
        if existing_user:
            raise ValidationError("User with this email already exists")

        # Hash password
        hashed_password = PasswordManager.hash_password(user_data.password)

        # Create user
        user = self.user_repo.create(
            {
                "email": user_data.email,
                "password_hash": hashed_password,
                "first_name": user_data.first_name,
                "last_name": user_data.last_name,
                "phone": user_data.phone,
            }
        )
        return user

    def login(self, email: str, password: str) -> Tuple[str, str]:
        """Login user and return tokens."""
        # Get user
        user = self.user_repo.get_by_email(email)
        if not user or not PasswordManager.verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")

        if not user.is_active:
            raise UnauthorizedError("User account is inactive")

        # Create tokens
        access_token = TokenManager.create_access_token(user.id, user.email)
        refresh_token = TokenManager.create_refresh_token(user.id)

        return access_token, refresh_token

    def verify_token(self, token: str) -> dict:
        """Verify and decode token."""
        payload = TokenManager.verify_token(token)
        user_id = int(payload.get("sub"))
        user = self.user_repo.get(user_id)
        if not user:
            raise UnauthorizedError("User not found")
        return payload
