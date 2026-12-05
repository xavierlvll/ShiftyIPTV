from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.backend.db.session import get_db
from src.backend.services.epg.epg_service import EPGService
from src.backend.services.epg.repository.epg_source_repository import EPGSourceRepository
from pydantic import BaseModel, HttpUrl
from typing import List
from datetime import datetime

router = APIRouter()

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
    last_import_for_at: datetime | None = None
    last_import_status: str | None = None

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
    return {'status': 'operational'}
