"""Security utilities for authentication and password handling."""
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings
from app.core.exceptions import UnauthorizedError


class PasswordManager:
    """Utility class for password hashing and verification."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode(), salt).decode()

    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode(), hashed_password.encode())


class TokenManager:
    """Utility class for JWT token management."""

    @staticmethod
    def create_token(
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None,
        token_type: str = "access",
    ) -> str:
        """Create a JWT token."""
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            if token_type == "access":
                expire = datetime.utcnow() + timedelta(
                    hours=settings.JWT_EXPIRATION_HOURS
                )
            else:
                expire = datetime.utcnow() + timedelta(
                    days=settings.JWT_REFRESH_EXPIRATION_DAYS
                )

        to_encode.update({"exp": expire, "type": token_type})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM,
        )
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Dict[str, Any]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
            )
            return payload
        except JWTError as e:
            raise UnauthorizedError(f"Invalid token: {str(e)}")

    @staticmethod
    def create_access_token(user_id: int, email: str) -> str:
        """Create an access token."""
        data = {"sub": str(user_id), "email": email}
        return TokenManager.create_token(data, token_type="access")

    @staticmethod
    def create_refresh_token(user_id: int) -> str:
        """Create a refresh token."""
        data = {"sub": str(user_id)}
        return TokenManager.create_token(data, token_type="refresh")
