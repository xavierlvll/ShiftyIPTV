from typing import List, Optional
from src.backend.services.channel.repository.channel_repository import ChannelRepository
from src.backend.models.models import Channel
from sqlalchemy.ext.asyncio import AsyncSession

class ChannelService:
    def __init__(self, repository: ChannelRepository):
        self.repository = repository

    async def get_channels_by_provider(self, provider_id: int) -> List[Channel]:
        return await self.repository.get_all_by_provider(provider_id)

    async def get_channel(self, channel_id: int) -> Optional[Channel]:
        return await self.repository.get_by_id(channel_id)

    async def create_channel(self, channel_data: dict) -> Channel:
        return await self.repository.create(channel_data)

    async def update_channel(self, channel_id: int, update_data: dict) -> Optional[Channel]:
        return await self.repository.update(channel_id, update_data)

    async def delete_channels_for_provider(self, provider_id: int) -> int:
        return await self.repository.delete_by_provider(provider_id)
