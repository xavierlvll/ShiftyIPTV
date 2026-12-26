from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from src.backend.db.session import get_db
from src.backend.services.epg.epg_service import EPGService
from src.backend.services.epg.repository.epg_source_repository import EPGSourceRepository
from src.backend.services.m3u.service.m3u_generator_service import M3UGeneratorService
from src.backend.services.channel.service.channel_service import ChannelService
from pydantic import BaseModel, HttpUrl
from typing import List
from datetime import datetime
import io

router = APIRouter()

async def get_m3u_generator(db: AsyncSession = Depends(get_db)) -> M3UGeneratorService:
    from src.backend.services.channel.repository.channel_repository import ChannelRepository
    channel_repo = Channel_repository(db)
    from src.backend.services.channel.service.channel_service import ChannelService
    channel_service = ChannelService(channel_repo)
    return M3UGeneratorService(channel_service)

@router.get("/xmltv")
async def get_xmltv_epg(generator: M3UGeneratorService = Depends(get_m3u_generator)) -> Response:
    """
    Returns the dynamically generated XMLTV EPG.
    """
    xml_content = await generator.generate_xmltv()
    return Response(content=xml_content, media_type="application/xml")

class EPGImportRequest(BaseModel):
    source_id: int

class EPGSourceCreate(BaseModel):
    name: str
    url: HttpUrl

class EPGSourceResponse(BaseModel):
    id: int
    name: str
    url: str
    enabled: bool
    last_import_at: str = None
    last_import_status: str = None

    class Config:
        from_attributes = True

@router.post('/sources', response_model=EPGSourceResponse)
async def create_epg_source(request: EPGSourceCreate, db: AsyncSession = Depends(get_db)):
    repo = EPGSourceRepository(db)
    source = await repo.create_source(request.name, str(request.url))
    return source

@router.get('/sources', response_model=List[EPGSourceResponse])
async def get_epg_sources(db: AsyncSession = Depends(get_db)):
    repo = EPGSourceRepository(db)
    sources = await repo.get_all_sources()
    return sources

@router.get('/sources/{source_id}', response_model=EPGSourceResponse)
async def get_epg_source(source_id: int, db: AsyncSession = Depends(get_db)):
    repo = EPGSourceRepository(db)
    source = await repo.get_source_by_id(source_id)
    if not source:
        raise HTTPException(status_code=404, detail='EPG Source not found')
    return source

@router.delete('/sources/{source_id}', response_model=bool)
async def delete_epg_source(source_id: int, db: AsyncSession = Depends(get_db)):
    repo = EPGSourceRepository(db)
    return await repo.delete_source(source_id)

@router.post('/import')
async def import_epg(request: EPGImportRequest, db: AsyncSession = Depends(get_db)):
    """
    Triggers an XMLTV EPG import from a specific EPGSource.
    """
    repo = EPGSourceRepository(db)
    service = EPGService(db)
    source = await repo.get_source_by_id(request.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="EPG source not found")
    try:
        channels_updated = await service.import_xmltv(source.url)
        await repo.update_source_status(source.id, "success", datetime.now().isoformat())
        return {'message': 'EPG import successful', 'channels_updated': channels_updated}
    except Exception as e:
        await repo.update_source_status(source.id, "failed", datetime.now().isoformat())
        raise HTTPException(status_code=400, detail=str(e))

@router.get('/status')
async def get_epg_status(db: AsyncSession = Depends(get_db)):
    """
    Retrieves the current status of the EPG management system.
    """
    repo = EPGSourceRepository(db)
    sources = await repo.get_all_sources()
    total_sources = len(sources)
    enabled_sources = len([s for s in sources if s.enabled])
    
    return {
        'status': 'operational',
        'api_version': '1.0.0',
        'stats': {
            'total_sources': total_sources,
            'enabled_sources': enabled_sources
        }
    }
