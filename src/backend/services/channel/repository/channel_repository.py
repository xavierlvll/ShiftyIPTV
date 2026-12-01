from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from src.backend.models.models import Provider, Channel
from typing import List, Optional

class ChannelRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_by_provider(self, provider_id: int) -> List[Channel]:
        result = await self.session.execute(
            select(Channel).where(Channel.provider_id == provider_id)
        )
        return result.scalars().all()

    async def get_by_id(self, channel_id: int) -> Optional[Channel]:
        result = await self.session.execute(select(Channel).where(Channel.id == channel_id))
        return result.scalar_one_or_none()

    async def create(self, channel_data: dict) -> Channel:
        channel = Channel(**channel_data)
        self.session.add(channel)
        await self.session.flush()
        return channel

    async def update(self, channel_id: int, update_data: dict) -> Optional[Channel]:
        stmt = update(Channel).where(Channel.id == channel_id)
        await self.session.execute(stmt.values(**update_data))
        return await self.get_by_id(channel_id)

    async def delete_by_provider(self, provider_id: int) -> int:
        result = await self.session.execute(
            delete(Channel).where(Channel.provider_id == provider_id)
        )
        return result.rowcount
