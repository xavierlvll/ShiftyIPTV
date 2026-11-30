import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.backend.services.hls.parser import HLSParser
from src.backend.services.hls.stream_service import HLSStreamService
from src.backend.services.hls.models import HLSPlaylist

@pytest.mark.asyncio
async def test_hls_stream_service_add_and_get_stream():
    # Setup
    mock_parser = AsyncMock(spec=HLSParser)
    service = HLSStreamService(mock_parser, refresh_interval=1)

    channel_id = "test_channel"
    playlist_url = "http://example.com/playlist.m3u8"

    mock_playlist = HLSPlaylist(
        master_playlist_url=playlist_url,
        media_playlist_url=playlist_url,
        segments=[],
        last_updated=asyncio.get_event_loop().time()
    )
    mock_parser.parse_playlist.return_value = mock_playlist

    # Start the service
    await service.start()

    # Add a stream
    await service.add_stream(channel_id, playlist_url)

    # Give it a moment to run the first loop
    await asyncio.sleep(0.1)

    # Verify the stream was added and the playlist is accessible
    status = await service.get_stream_status(channel_id)
    assert status is not None
    assert status.master_playlist_url == playlist_url

    # Clean up
    await service.stop()

@pytest.mark.asyncio
async def test_hls_stream_service_remove_stream():
    # Setup
    mock_parser = AsyncMock(spec=HLSParser)
    service = HLSStreamService(mock_parser, refresh_interval=1)

    channel_id = "test_channel_remove"
    playlist_url = "http://example.com/playlist_remove.m3u8"

    # Start the service
    await service.start()

    # Add a stream
    await service.add_stream(channel_id, playlist_url)
    await asyncio.sleep(0.1)

    # Verify it's there
    assert await service.get_stream_status(channel_id) is not None

    # Remove it
    await service.remove_stream(channel_id)

    # Verify it's gone
    assert await service.get_stream_status(channel_id) is None

    # Clean up
    await service.stop()
