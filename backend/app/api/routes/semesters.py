"""Semester routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_semesters():
    """Get all semesters."""
    return {"message": "Get all semesters"}
