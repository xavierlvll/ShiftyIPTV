import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from src.backend.services.streaming.engine.core import StreamingEngine, StreamSession
from src.backend.models.models import Channel

@pytest.mark.asyncio
async def test_streaming_engine_get_or_create_session():
    # Setup
    engine = StreamingEngine()
    mock_channel_service = AsyncMock()
    mock_channel = MagicMock(spec=Channel)
    mock_channel.id = 1
    mock_channel.stream_url = "http://example.com/stream.m3u8"
    mock_channel_service.get_channel_by_id.return_value = mock_channel
    
    # Execute
    session = await engine.get_or_create_for_channel(1, mock_channel_service)
    
    # Verify
    assert session is not None
    assert session.channel_id == 1
    assert session.stream_url == "http://example.com/stream.m3u8"
    assert 1 in engine.active_sessions
    mock_channel_service.get_channel_by_id.assert_called_once_with(1)

@pytest.mark.asyncio
async def test_streaming_engine_stop_session():
    # Setup
    engine = StreamingEngine()
    mock_channel_service = AsyncMock()
    mock_channel = MagicMock(spec=Channel)
    mock_channel.id = 1
    mock_channel.stream_url = "http://example.com/stream.m3u8"
    mock_channel_service.get_channel_by_id.return_value = mock_channel
    
    session = await engine.get_or_create_for_channel(1, mock_channel_service)
    
    # Execute
    await engine.stop_session(1)
    
    # Verify
    assert 1 not in engine.active_sessions
    assert session.is_active is False
