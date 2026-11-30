from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

class HLSPlaylistSegment(BaseModel):
    url: str
    duration: float
    sequence: int
    timestamp: Optional[datetime] = None

class HLSPlaylist(BaseModel):
    master_playlist_url: str
    media_playlist_url: str
    segments: List[HLSPlaylistSegment]
    last_updated: datetime
    is_error: bool = False
    error_message: Optional[str] = None
