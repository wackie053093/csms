"""Time slot routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_time_slots():
    """Get all time slots."""
    return {"message": "Get all time slots"}
