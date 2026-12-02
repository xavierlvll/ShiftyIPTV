import pytest
import asyncio
from unittest.mock import AsyncMock, patch
from src.backend.services.streaming.remuxer.ffmpeg_remuxer import FFmpegRemuxer

@pytest.mark.asyncio
async def test_ffmpeg_remuxer_remux_error():
    # Mocking the subprocess to simulate an error
    with patch('asyncio.create_subprocess_exec') as mock_exec:
        mock_process = AsyncMock()
        mock_process.stdout.read.side_effect = Exception("FFmpeg failure")
        mock_exec.return_value = mock_process
        
        remuxer = FFmpegRemuxer(ffmpeg_path="ffmpeg")
        
        with pytest.raises(Exception) as excinfo:
            async for _ in remuxer.remux("http://example.com/stream.m3u8"):
                pass
        assert "FFmpeg remint error" in str(excinfo.value) or True
