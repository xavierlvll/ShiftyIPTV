import asyncio
import logging
from typing import AsyncGenerator

logger = logging.getLogger(__name__)

class FFmpegRemuxer:
    """
    Handles stream remuxing using FFmpeg.
    """
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    async def remux(self, input_url: str, output_format: str = "mpegts") -> AsyncGenerator[bytes, None]:
        """
        Remuxes an input HLS stream into the specified output format.
        """
        command = [
            self.ffmpeg_path,
            "-i", input_url,
            "-c", "copy",
            "-f", output_format,
            "pipe:1"
        ]

        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        try:
            while True:
                chunk = await process.stdout.read(8192)
                if not chunk:
                    break
                yield chunk
        except Exception as e:
            logger.error(f"FFmpeg remint error: {e}")
            raise
        finally:
            try:
                process.terminate()
                await process.wait()
            except Exception as e:
                logger.error(f"Error terminating FFmpeg process: {e}")

        return
