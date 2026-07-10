"""Program routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_programs():
    """Get all programs."""
    return {"message": "Get all programs"}
