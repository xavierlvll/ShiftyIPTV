from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from src.backend.models.models import Provider, Channel
from typing import List, Optional

class ProviderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> List[Provider]:
        result = await self.session.execute(select(Provider))
        return result.scalars().all()

    async def get_by_id(self, provider_id: int) -> Optional[Provider]:
        result = await self.session.execute(select(Provider).where(Provider.id == provider_id))
        return result.scalar_one_or_none()

    async def create(self, name: str, url: str, provider_type: str = "m3u") -> Provider:
        provider = Provider(name=name, url=url, type=provider_type)
        self.session.add(provider)
        await self.session.flush()
        return provider

    async def update(self, provider_id: int, name: Optional[str] = None, url: Optional[str] = None, enabled: Optional[bool] = None) -> Optional[Provider]:
        stmt = update(Provider).where(Provider.id == provider_id)
        updates = {}
        if name is not None: updates["name"] = name
        if url is not None: updates["url"] = url
        if enabled is not None: updates["enabled"] = enabled
        
        if updates:
            await self.session.execute(stmt.values(**updates))
            return await self.get_by_id(provider_id)
        return await self.get_by_id(provider_id)

    async def delete(self, provider_id: int) -> bool:
        result = await self.session.execute(delete(Provider).where(Provider.id == provider_id))
        return result.rowcount > 0
