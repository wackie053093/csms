"""Room routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_rooms():
    """Get all rooms."""
    return {"message": "Get all rooms"}
