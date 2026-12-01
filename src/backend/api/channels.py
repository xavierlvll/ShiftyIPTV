from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
from src.backend.db.session import get_db
from src.backend.models.models import Provider, Channel
from src.backend.schemas.schemas import Channel, ChannelCreate
from src.backend.services.channel.service.channel_service import ChannelService
from src.backend.services.channel.repository.channel_repository import ChannelRepository

router = APIRouter()

@router.post("/", response_model=Channel)
async def create_channel(channel_in: ChannelCreate, db: AsyncSession = Depends(get_db),
                         channel_repository: ChannelRepository = Depends(lambda db: ChannelRepository(db))):
    service = ChannelService(channel_repository)
    return await service.create_channel(channel_in.dict())

@router.get("/", response_model=List[Channel])
async def read_channels(provider_id: int = None, db: AsyncSession = Depends(get_api_db if 'get_api_db' in locals() else get_db),
                        channel_repository: ChannelRepository = Depends(lambda db: ChannelRepository(db))):
    service = ChannelService(channel_repository)
    if provider_id:
        return await service.get_channels_by_provider(provider_id)
    return []

@router.get("/{channel_id}", response_model=Channel)
async def read_channel(channel_id: int, db: AsyncSession = Depends(get_db),
                       channel_repository: ChannelRepository = Depends(lambda db: ChannelRepository(db))):
    service = ChannelService(channel_repository)
    channel = await service.get_channel(channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return channel

@router.patch("/{channel_id}", response_model=Channel)
async def update_channel(channel_id: int, channel_update: dict, db: AsyncSession = Depends(get_api_db if 'get_api_db' in locals() else get_db),
                         channel_repository: ChannelRepository = Depends(lambda db: ChannelRepository(db))):
    service = ChannelService(channel_repository)
    updated_channel = await service.update_channel(channel_id, channel_update)
    if not updated_channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return updated_channel

@router.delete("/{channel_id}", response_model=bool)
async def delete_channel(channel_id: int, db: AsyncSession = Depends(get_api_db if 'get_api_db' in locals() else get_db),
                         channel_repository: ChannelRepository = Depends(lambda db: ChannelRepository(db))):
    service = ChannelService(channel_repository)
    return await service.delete_channel(channel_id)
