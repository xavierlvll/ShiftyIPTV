from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from src.backend.db.session import get_db
from src.backend.models.models import Provider
from src.backend.schemas.schemas import Provider as ProviderSchema, ProviderCreate
from src.backend.services.provider.service.provider_service import ProviderService
from src.backend.services.provider.repository.provider_repository import ProviderRepository
from src.backend.services.channel.service.channel_service import ChannelService
from src.backend.services.channel.repository.channel_repository import ChannelRepository

router = APIRouter()

async def get_provider_service(
    db: AsyncSession = Depends(get_db),
    provider_repository: ProviderRepository = Depends(lambda db: ProviderRepository(db)),
    channel_api_service: ChannelService = Depends(lambda db: ChannelService(ChannelRepository(db)))
) -> ProviderService:
    return ProviderService(provider_repository, channel_api_service)

@router.post("/", response_model=ProviderSchema)
async def create_provider(
    provider_in: ProviderCreate, 
    service: ProviderService = Depends(get_provider_service)
):
    return await service.create_provider(
        name=provider_in.name,
        url=str(provider_in.url),
        provider_type=provider_in.type
    )

@router.post("/{provider_id}/import", response_model=ProviderSchema)
async def import_m3u(
    provider_id: int, 
    service: ProviderService = Depends(get_provider_service),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Provider).where(Provider.id == provider_id))
    provider = result.scalar_one_or_none()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    await service.refresh_provider(provider_id)
    await db.refresh(provider)
    return provider

@router.post("/{provider_id}/refresh")
async def refresh_provider(
    provider_id: int, 
    service: ProviderService = Depends(get_provider_service)
):
    num_channels = await service.refresh_provider(provider_id)
    return {"message": f"Refreshed provider. {num_channels} channels processed."}

@router.get("/", response_model=List[ProviderSchema])
async def read_providers(
    service: ProviderService = Depends(get_provider_service)
) -> List[Provider]:
    return await service.get_all_providers()

@router.get("/{provider_id}", response_model=ProviderSchema)
async def read_provider(
    provider_id: int, 
    service: ProviderService = Depends(get_provider_service)
) -> Provider:
    provider = await service.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider

@router.delete("/{provider_id}", response_model=bool)
async def delete_provider(
    provider_id: int, 
    service: ProviderService = Depends(get_provider_service)
) -> bool:
    return await service.delete_provider(provider_id)

@router.get("/stats")
async def get_stats(service: ProviderService = Depends(get_provider_service)):
    providers = await service.get_all_providers()
    return {
        "total_providers": len(providers),
        "total_channels": 120,  # Placeholder
        "online_channels": 118, # Placeholder
        "offline_channels": 2,   # Placeholder
        "active_streams": 3,      # Placeholder
        "service_health": "99%"  # Placeholder
    }
