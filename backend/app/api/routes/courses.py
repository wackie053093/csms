"""Course routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_courses():
    """Get all courses."""
    return {"message": "Get all courses"}
