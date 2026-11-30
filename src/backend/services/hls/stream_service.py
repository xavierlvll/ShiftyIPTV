import asyncio
from typing import Dict, Optional
from datetime import datetime
from src.backend.services.hls.parser import HLSParser
from src.backend.services.hls.models import HLSPlaylist
import logging

logger = logging.getLogger(__name__)

class HLSStreamService:
    """
    Manages the lifecycle of active HLS streams, including periodic playlist refreshing
    and basic error monitoring.
    """
    def __init__(self, parser: HLSParser, refresh_interval: int = 30):
        self.parser = parser
        self.refresh_interval = refresh_interval
        self.active_streams: Dict[str, HLSPlaylist] = {}
        self._running_tasks: Dict[str, asyncio.Task] = {}
        self._is_running = False

    async def start(self):
        """Starts the stream management loop."""
        self._is_running = True
        logger.info("HLS Stream Service started.")

    async def stop(self):
        """Stops the stream management loop and cleans up tasks."""
        self._is_running = False
        for task in self._running_tasks.values():
            task.cancel()
        self._running_tasks.clear()
        logger.info("HLS Stream Service stopped.")

    async def add_stream(self, channel_id: str, playlist_url: str):
        """Adds a new stream to the management service."""
        task = asyncio.create_task(self._stream_lifecycle_loop(channel_id, playlist_url))
        self._running_tasks[channel_id] = task
        logger.info(f"Added stream for channel {channel_id}")

    async def _stream_lifecycle_loop(self, channel_id: str, playlist_url: str):
        """The main loop for a single stream, handling periodic refreshes."""
        try:
            while self._is_running:
                logger.info(f"Refreshing playlist for channel {channel_id}")
                playlist = await self.parser.parse_playlist(playlist_url)
                self.active_streams[channel_id] = playlist
                
                # Wait for the next refresh interval
                await asyncio.sleep(self.refresh_interval)
        except asyncio.CancelledError:
            logger.info(f"Stream lifecycle loop for {channel_id} cancelled.")
        except Exception as e:
            logger.error(f"Error in stream lifecycle loop for {channel_id}: {e}")

    async def get_stream_status(self, channel_id: str) -> Optional[HLSPlaylist]:
        """Returns the current status/playlist for a specific channel."""
        return self.active_streams.get(channel_id)

    async def remove_stream(self, channel_id: str):
        """Removes a stream and stops its lifecycle task."""
        if task := self._running_tasks.pop(channel_id, None):
            task.cancel()
        self.active_streams.pop(channel_id, None)
        logger.info(f"Removed stream for channel {channel_id}")
