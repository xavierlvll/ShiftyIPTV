import asyncio
import logging
import httpx
import datetime
from typing import Dict, List, Optional, Any
from src.backend.models.models import Channel

from src.backend.services.streaming.engine.segment_tracker import SegmentTracker
logger = logging.getLogger(__name__)

class StreamSession:
    """Represents an active downstream connection to a channel with session-specific tracking."""
    def __init__(self, channel_id: int, stream_url: str):
        self.channel_id = channel_id
        self.stream_url = stream_url
        self.is_active = True
        self.last_segment_received_at: Optional[datetime.datetime] = None
        self.last_segment_time = None
        self.failure_count = 0
        self.error_log: List[str] = []
        self.start_time = asyncio.get_event_loop().time()
        self.last_segment_sequence: Optional[int] = None
        self.segments_tracked: int = 0
        self.needs_remux: bool = False
        self.tracker = SegmentTracker(channel_id)

class StreamingEngine:
    """The core engine responsible for managing HLS stream sessions and continuity."""
    def __init__(self):
        self.active_sessions: Dict[int, StreamSession] = {}
        self._lock = asyncio.Lock()

    async def get_or_create_for_channel(self, channel_id: int, channel_service: Any) -> Optional[StreamSession]:
        """Retrieves or creates a stream session for a given channel ID."""
        async with self._lock:
            if channel_id in self.active_sessions:
                return self.active_sessions[channel_id]
            
            channel = await channel_service.get_channel_by_id(channel_id)
            if not channel:
                return None
                
            session = StreamSession(channel.id, channel.stream_url)
            self.active_sessions[channel.id] = session
            # Trigger periodic playlist/segment monitoring
            asyncio.create_task(self._monitor_session(session, channel_service))
            return session
            
    async def _monitor_session(self, session: StreamSession, channel_service: Any):
        """Background task to monitor the health and continuity of a stream session."""
        from src.backend.services.streaming.engine.m3u8_parser import M3U8Parser
        while session.is_active:
            try:
                await asyncio.sleep(10)  # Check every 10 seconds
                if not session.stream_url:
                    continue
                
                async with httpx.AsyncClient(timeout=5.0) as client:
                    response = await client.get(session.stream_url)
                    if response.status_code != 200:
                        session.failure_count += 1
                        logger.warning(f"Session {session.channel_id} upstream error: {response.status_code}")
                        continue
                    
                    # Perform HLS parsing to check for playlist updates/discontinuities
                    parser = M3U8Parser(response.text, base_url=session.stream_url)
                    is_master, playlists, segments, seq = parser.parse()
                    
                    if is_master and playlists:
                        # If it's a master playlist, we might need to switch to a media playlist
                        new_url = playlists[0]
                        if new_url != session.stream_url:
                            logger.info(f"Session {session.channel_id} detected master playlist update. Switching to {new_url}")
                            session.stream_url = new_url
                    
                            session.needs_remux = True

                    if segments:
                        session.last_segment_time = asyncio.get_event_loop().time()
                        session.failure_count = 0 # Reset failure count on successful fetch
                    
                        # Track new segments using the SegmentTracker
                        for segment_url in segments:
                            anomalies = session.tracker.track_segment(segment_url)
                            if anomalies:
                                for anomaly in anomalies:
                                    logger.warning(f"Session {session.channel_id} anomaly: {anomaly}")
                                    session.error_log.append(anomaly)
                        
                        session.segments_tracked += len(segments)
                    
                    if seq is not None:
                        session.last_segment_sequence = seq

            except Exception as e:
                session.error_log.append(f"Monitor error: {str(e)}")
                logger.error(f"Monitoring error for session {session.channel_id}: {e}")
                await asyncio.sleep(30) # Wait longer on error
            
            if session.failure_count > 5:
                logger.error(f"Session {session.channel_id} reached max failure threshold. Deactivating.")
                session.is_active = False


    async def stop_session(self, channel_id: int):
        async with self._lock:
            if channel_id in self.active_sessions:
                self.active_sessions[channel_id].is_active = False
                del self.active_sessions[channel_id]

    async def handle_stream_request(self, channel_id: int, client_request: Any, channel_service: Any):
        """
        Handles an incoming HTTP request for a stream.
        """
        session = await self.get_or_create_for_channel(channel_id, channel_service)
        if not session:
            return None
        
        # Implementation for stream delivery will go here. This method is a placeholder for handling request-specific logic.
        return session
