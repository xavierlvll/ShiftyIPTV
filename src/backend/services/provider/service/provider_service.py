from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from src.backend.models.models import Provider, Channel
from src.backend.services.provider.repository.provider_repository import ProviderRepository
from src.backend.services.channel.service.channel_service import ChannelService
from src.backend.services.provider.service.parser.m3u_parser import M3UParser

class ProviderService:
    def __init__(self, provider_repository: ProviderRepository, channel_service: ChannelService):
        self.provider_repository = provider_repository
        self.channel_service = channel_service
        self.m3u_parser = M3UParser()

    async def get_all_providers(self) -> List[Provider]:
        return await self.provider_repository.get_all()

    async def get_provider(self, provider_id: int) -> Optional[Provider]:
        return await self.session_get_provider(provider_id)

    async def session_get_provider(self, provider_id: int) -> Optional[Provider]:
        # This is a helper to bypass the need for full dependency injection in simple calls if needed
        # But in a real app, we'd use the repository directly.
        return await self.provider_repository.get_by_id(provider_id)

    async def create_provider(self, name: str, url: str, provider_type: str = "m3u") -> Provider:
        return await self.provider_repository.create(name, url, provider_type)

    async def update_provider(self, provider_id: int, name: Optional[str] = None, url: Optional[str] = None, enabled: Optional[bool] = None) -> Optional[Provider]:
        return await self.provider_repository.update(provider_id, name, url, enabled)

    async def delete_provider(self, provider_id: int) -> bool:
        # Before deleting provider, we should delete their channels
        await self.channel_service.delete_channels_for_provider(provider_id)
        return await self.provider_repository.delete(provider_id)

    async def refresh_provider(self, provider_id: int) -> int:
        provider = await self.provider_repository.get_by_id(provider_id)
        if not provider or provider.type != "m3u":
            return 0

        try:
            # 1. Parse the M3U playlist
            channels_data = await self.m3u_parser.parse(provider.url)
            
            if not channels_data:
                return 0

            # 2. Clear existing channels for this provider to avoid duplicates/stale data
            await self.channel_service.delete_channels_for_provider(provider_id)

            # 3. Create new channels
            count = 0
            for name, stream_url, group, logo, epg_id in channels_data:
                await self.channel_service.create_channel({
                    "provider_id": provider_id,
                    "name": name,
                    "stream_url": stream_url,
                    "group": group,
                    "logo": logo,
                    "epg_id": epg_id
                })
                count += 1

            # 4. Update provider's last refresh time
            from datetime import datetime
            await self.provider_repository.update(provider_id, last_refresh=datetime.now())
            
            return count
        except Exception as e:
            # In a real app, we'd log this error properly
            print(f"Error refreshing provider {provider_id}: {e}")
            return 0
