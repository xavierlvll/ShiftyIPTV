from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from src.backend.models.models import EPGSource
from typing import List, Optional

class EPGSourceRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_source(self, name: str, url: str) -> EPGSource:
        source = EPGSource(name=name, url=url)
        self.db.add(source)
        await self.db.commit()
        await self.db.refresh(source)
        return source

    async def get_all_sources(self) -> List[EPGSource]:
        result = await self.db.execute(select(EPGSource))
        return list(result.scalars().all())

    async def get_source_by_id(self, source_id: int) -> Optional[EPGSource]:
        result = await self.db.execute(select(EPGSource).where(EPGSource.id == source_id))
        return result.scalar_one_or_none()

    async def update_source_status(self, source_id: int, status: str, last_import: str = None) -> bool:
        update_stmt = (
            update(EPGSource)
            .where(EPGSource.id == source_id)
            .values(last_import_status=status, last_import_at=last_import)
        )
        result = await self.db.execute(update_stmt)
        await self.db.commit()
        return result.rowcount > 0

    async def delete_source(self, source_id: int) -> bool:
        result = await self.db.execute(delete(EPGSource).where(EPGSource.id == source_id))
        await self.db.commit()
        return result.rowcount > 0
