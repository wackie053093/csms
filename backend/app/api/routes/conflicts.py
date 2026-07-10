"""Conflict detection routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_conflicts():
    """Get all conflicts."""
    return {"message": "Get all conflicts"}


@router.post("/detect")
async def detect_conflicts():
    """Detect conflicts in schedule."""
    return {"message": "Conflicts detected"}
