import asyncio
from src.backend.services.hls.parser import HLSParser

async def main():
    parser = HLSParser()
    m3u8 = '#EXTM3U\n#EXTINF:10.0,Segment1\nhttp://example.com/seg1.ts\n#EXTINF:5.0,Segment 2\nhttp://example.com/seg2.ts'
    playlist = await parser._parse_content('http://test.com', m3u8)
    print(f'Segments: {len(playlist.segments)}')
    if len(playlist.segments) > 0:
        print(f'Segment 1 duration: {playlist.segments[0].duration}')
    print('Done')

if __name__ == "__main__":
    asyncio.run(main())
