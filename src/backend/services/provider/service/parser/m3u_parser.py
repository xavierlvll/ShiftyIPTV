import httpx
import re
from typing import List, Tuple, Optional
from datetime import datetime
from src.backend.models.models import Provider, Channel

class M3UParser:
    """
    A parser for M3U playlists that extracts channel information.
    """
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout

    async def parse(self, url: str) -> List[Tuple[str, str, str, str, str]]:
        """
        Parsim an M3U playlist and returns a list of channel data.
        Each element is a tuple: (name, stream_url, group_title, logo_url, epg_id)
        """
        channels = []
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                content = response.text
                
                # Split by #EXTINF lines
                parts = re.split(r'#EXTINF:', content)
                # The first part is the #EXTM3U header, skip it
                for part in parts[1:]:
                    # Extract duration and metadata
                    # Format: <duration>,<name>
                    
                    # Split by comma to separate duration/name from rest
                    first_split = part.split(',', 1)
                    if len(first_split) < 2:
                        continue
                        
                    duration_str = first_split[0]
                    rest = first_split[1]
                    
                    # The name is the first part of 'rest' before the next newline
                    lines = rest.splitlines()
                    if not lines:
                        continue
                        
                    name = lines[0].strip()
                    
                    # Look for other metadata like group-title or logo in the 'rest' content
                    group_title = ""
                    logo_url = ""
                    epg_api_name = ""
                    
                    # Search for group-title="..."
                    group_match = re.search(r'group-title="([^"]*)"', part)
                    if group_match:
                        group_title = group_match.group(1)
                        
                    # Search for logo="..."
                    logo_match = re.search(r'logo="([^"]*)"', part)
                    if logo_match:
                        logo_url = logo_match.group(1)
                        
                    # Search for tvg-id="..."
                    epg_match = re.search(r'tvg-id="([^"]*)"', part)
                    if epg_match:
                        epg_api_name = epg_match.group(1)

                    # The stream URL is typically the next non-# line after the metadata
                    stream_url = ""
                    for line in lines[1:]:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            stream_url = line
                            break
                    
                    if stream_url:
                        channels.append((name, stream_url, group_title, logo_url, epg_api_name))

                return channels
            except Exception as e:
                print(f"Error parsing M3U: {e}")
                return []

