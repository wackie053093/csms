"""System settings routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_settings():
    """Get system settings."""
    return {"message": "Get system settings"}


@router.put("/")
async def update_settings():
    """Update system settings."""
    return {"message": "Settings updated"}
