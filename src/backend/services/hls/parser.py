import httpx
from lxml import etree
from datetime import datetime
from typing import List, Optional
from src.backend.services.hls.models import HLSPlaylist, HLSPlaylistSegment

class HLSParser:
    """
    Parsable HLS playlists (m3u8) and handles the complexities of HLS parsing.
    """
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout

    async def parse_playlist(self, url: str) -> HLSPlaylist:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                content = response.text
                return await self._parse_content(url, content)
            except Exception as e:
                return HLSPlaylist(
                    master_playlist_url=url,
                    media_playlist_url=url,
                    segments=[],
                    last_updated=datetime.now(),
                    is_error=True,
                    error_message=str(e)
                )

    async def _parse_content(self, url: str, content: str) -> HLSPlaylist:
        segments = []
        lines = content.splitlines()

        current_duration = 0.0
        current_sequence = 0
        media_playlist_url = url

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith("#EXT-X-STREAM-INF:"):
                # This is a master playlist, we need to find the associated media playlist URL
                # For simplicity in this implementation, we'll assume the next line is the URL
                pass
            elif line.startswith("#EXTINF:"):
                try:
                    parts = line.split(":")
                    if len(parts) > 1:
                        duration_part = parts[1].split(",")[0]
                        current_duration = float(duration_part)
                except (ValueError, IndexError):
                    current_duration = 0.0
            elif line.startswith("#EXT-X-DISCONTINUITY"):
                # Handle discontinuity marker - reset sequence and duration for the new segment stream
                current_sequence = 0
                current_duration = 0.0
            elif line.startswith("#"):
                continue
            else:
                # Check if this is a media playlist URL (if it's a master playlist)
                # This is a simplified logic for the prototype
                if line.startswith("http") or line.startswith("/"):
                    # In a real master playlist, this would be the URL to the media playlist
                    # For now, we'll just treat it as a segment URL if it's not the primary one
                    pass
                
                segments.append(HLSPlaylistSegment(
                    url=line,
                    duration=current_duration,
                    sequence=current_sequence,
                    timestamp=datetime.now()
                ))
                current_sequence += 1
                current_duration = 0.0

        return HLSPlaylist(
            master_playlist_url=url,
            media_playlist_url=media_playlist_url,
            segments=segments,
            last_updated=datetime.now()
        )
