"""User routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_users():
    """Get all users."""
    return {"message": "Get all users"}


@router.get("/{user_id}")
async def get_user(user_id: int):
    """Get user by ID."""
    return {"user_id": user_id}
