import asyncio

class MockHLSProvider:
    def __init__(self, playlist_url, segments=None):
        self.playlist_url = playlist_url
        self.segments = segments or []

    async def get_playlist(self):
        return self.playlist_url

    async def get_segment(self, segment_url):
        return segment_url

