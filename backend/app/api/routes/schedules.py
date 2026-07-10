"""Schedule routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_schedules():
    """Get all schedules."""
    return {"message": "Get all schedules"}


@router.post("/generate")
async def generate_schedule():
    """Generate schedule automatically."""
    return {"message": "Schedule generated"}
