from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from src.backend.db.session import get_db
from src.backend.services.channel_service import ChannelService
import datetime

router = APIRouter()

@router.get("/events")
async def get_events(channel_id: str = None, request: Request = None, db: AsyncSession = Depends(get_db)):
    """
    Retrieves the event history from the StreamMonitor.
    """
    if request and hasattr(request.app.state, "monitor"):
        monitor = request.app.state.monitor
        if channel_id:
            return monitor.get_history(int(channel_id))
        return monitor.get_history()
    return []

@router.post("/events/clear")
async def clear_events(channel_id: str = None, request: Request = None, db: AsyncSession = Depends(get_db)):
    """
    Clears the event history for a specific channel or globally.
    """
    if request and hasattr(request.app.state, "monitor"):
        monitor = request.app.state.monitor
        if channel_id:
            monitor.clear_history(int(channel_id))
            return {"message": f"Events cleared for channel {channel_id}"}
        monitor.clear_history()
        return {"message": "All events cleared"}
    return {"message": "Monitor not available"}
