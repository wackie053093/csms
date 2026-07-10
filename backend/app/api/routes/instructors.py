"""Instructor routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_instructors():
    """Get all instructors."""
    return {"message": "Get all instructors"}


@router.post("/")
async def create_instructor():
    """Create a new instructor."""
    return {"message": "Instructor created"}
