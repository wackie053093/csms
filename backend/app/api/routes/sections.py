"""Section routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_sections():
    """Get all sections."""
    return {"message": "Get all sections"}
