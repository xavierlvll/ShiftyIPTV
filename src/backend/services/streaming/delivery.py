from fastapi import Request, Response, HTTPException
from fastapi.responses import StreamingResponse
import logging
import httpx
import asyncio
from src.backend.services.streaming.engine.core import StreamingEngine, StreamSession
from src.backend.models.models import Channel
from src.backend.services.channel_service import ChannelService
from src.backend.db.session import AsyncSession

from src.backend.services.streaming.remuxer.ffmpeg_remuxer import FFmpegRemuxer

logger = logging.getLogger(__name__)


class StreamDeliveryService:
    def __init__(self, db: AsyncSession, engine: StreamingEngine):
        self.db = db
        self.engine = engine


    async def get_stream_response(self, channel_int: int, request: Request) -> Response:
        """
        Handles the incoming HTTP request for a stream and streams the content from the upstream.
        """
        channel_service = ChannelService(self.db)
        channel = await channel_service.get_channel(channel_int)

        if not channel or not channel.is_enabled:
            raise HTTPException(status_code=404, detail="Channel not found or disabled")

        # Decide whether to use direct passthrough or FFmpeg remuxing
        # For now, we will always use passthrough unless a specific flag is set (stub for future logic)
        session = await self.engine.get_or_create_for_channel(channel_int, channel_service)
        if not session:
            raise HTTPException(status_code=500, detail="Failed to create stream session")

        use_remuxing = request.query_params.int("remux", "false").lower() == "true"

        if use_remuxing or session.needs_remux:
            remuxer = FFmpegRemuxer(ffmpeg_path="ffmpeg")
            async def remux_generator():
                try:
                    async for chunk in remuxer.remux(session.stream_url):
                        yield chunk
                    # Successfully finished remuxing or stream ended
                    session.needs_remux = False
                except Exception as e:
                    logger.error(f"FFmpeg remux error for channel {channel_int}: {e}")
                    session.error_log.append(f"Remux error: {e}")
                    session.needs_remux = False
                    yield b"Remux error, please try again."
            return StreamingResponse(remux_generator(), media_type="application/octet-stream")

        async def stream_generator():
            remuxer = FFmpegRemuxer(ffmpeg_path="ffmpeg")
            while session.is_active:
                current_url = session.stream_url
                use_remux = use_remuxing or session.needs_remux
                try:
                    if use_remux:
                        async for chunk in remuxer.remux(current_url):
                            yield chunk
                        if session.needs_remux:
                            session.needs_remux = False
                    else:
                        async with httpx.AsyncClient(timeout=None) as client:
                            async with client.stream("GET", current_url) as response:
                                if response.status_code != 200:
                                    logger.error(f"Stream error for channel {channel_int}: Upstream returned {response.status_code}")
                                    session.error_log.append(f"Upstream error: {response.status_code}")
                                    await asyncio.sleep(5)
                                    continue

                                async for chunk in response.aiter_bytes():
                                    if session.stream_url != current_url:
                                        logger.info(f"Session {session.channel_id} stream URL changed from {current_url} to {session.stream_url}. Reconnecting...")
                                        break
                                    yield chunk
                                    
                                    # Check for segment anomalies in the tracker
                                    if session.error_log:
                                        recent_anomalies = [err for err in session.error_log if "anomaly" in err.lower()]
                                        if recent_anomalies:
                                            logger.warning(f"Session {session.channel_id} detected segment anomalies: {recent_anomalies}")
                                            # Periodically clear old anomalies to prevent log bloat
                                            session.error_log = [err for err in session.error_log if "anomaly" not in err.lower()]
                except Exception as e:
                    session.error_log.append(f"Connection error: {str(e)}")
                    logger.error(f"Streaming error for channel {channel_int}: {e}")
                    await asyncio.sleep(5)
            
            yield b"Stream connection closed"

        return StreamingResponse(stream_generator(), media_type="application/octet-stream")
