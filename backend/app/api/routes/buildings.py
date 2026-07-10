"""Building routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_buildings():
    """Get all buildings."""
    return {"message": "Get all buildings"}
