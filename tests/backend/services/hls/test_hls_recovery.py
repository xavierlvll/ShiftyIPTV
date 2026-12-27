import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from src.backend.services.streaming.engine.hls_manager import HLSManager
from src.backend.services.streaming.engine.core import StreamSession
from src.backend.services.streaming.engine.monitor import StreamMonitor

@pytest.mark.asyncio
async def test_hls_manager_recovery_on_error():
    # Setup
    monitor = StreamMonitor()
    session = StreamSession(channel_id=1, stream_url="http://example.com/playlist.m3u8")
    manager = HLSManager(session, monitor)
    
    # Start the manager
    await manager.start("http://example.com/playlist.m3u8")
    
    # Simulate a failure by monkeypatching the refresh method
    async def mock_refresh_error(*args, **kwargs):
        raise Exception("Simulated network failure")
    
    manager._refresh_playlist = AsyncMock(side_effect=mock_refresh_error)
    
    # Wait for a few loops to occur
    await asyncio.sleep(0.5)
    
    # Verify that the error was logged in the monitor
    events = monitor.get_history(1)
    assert any("playlist_error" in e["event_type"] for e in events)
    assert any("Simulated network failure" in e["description"] for e in events)
    
    # Verify failure count increased
    assert session.failure_count > 0
    
    # Clean up
    await manager.stop()

