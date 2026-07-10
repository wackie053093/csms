"""Report generation routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/teaching-load")
async def teaching_load_report():
    """Generate teaching load report."""
    return {"message": "Teaching load report"}


@router.get("/room-utilization")
async def room_utilization_report():
    """Generate room utilization report."""
    return {"message": "Room utilization report"}
