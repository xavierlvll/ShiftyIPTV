from src.backend.db.session import AsyncSession
from src.backend.models.models import Channel, Program, EPGSource
import httpx
from typing import Any
from lxml import etree
from datetime import datetime
from src.backend.services.epg.repository.epg_source_repository import EPGSourceRepository

class EPGService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.channel_cache = {}

    async def import_xmltv(self, source_id: int) -> int:
        """
        Fetches and parses an XMLTV EPG file from a specific EPGSource,
        updating the database with program information and updating the source status.
        """
        repo = EPGSourceRepository(self.db)
        source = await repo.get_source_by_id(source_id)
        if not source:
            raise Exception(f"EPG Source not found: {source_id}")
        
        url = source.url
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url)
                if response.status_code != 200:
                    raise Exception(f"Failed to fetch EPG: {response.status_code}")
                content = response.text
            except Exception as e:
                await repo.update_import_status(source_id, "failed", str(e))
                raise Exception(f"Error fetching EPG: {str(e)}")

        try:
            parser = etree.XMLParser(recover=True)
            tree = etree.fromstring(content.encode('utf-8'), parser=parser)
        except Exception as e:
            await repo.update_import_status(source_id, "failed", f"XML Parse Error: {str(e)}")
            raise Exception(f"Failed to parse XMLTV: {str(e)}")

        channels_updated = 0
        try:
            for program_element in tree.xpath("//*[local-name()='program']"):
                program_title = program_element.findtext("{*}title")
                program_desc = program_element.findtext("{*}desc")
                program_start_str = program_element.get("start")
                program_stop_str = program_element.get("stop")

                if not program_title or not program_start_str or not program_stop_str:
                    continue

                try:
                    start_dt = datetime.strptime(program_start_str[:14], "%Y%m%d%H%M%S")
                    stop_dt = datetime.strptime(program_stop_str[:14], "%Y%m%d%H%M%S")
                except ValueError:
                    continue

                channel_id_in_xml = program_element.get("channel")

                if not channel_id_in_xml:
                    continue

                if channel_id_in_xml not in self.channel_cache:
                    from sqlalchemy import select
                    from src.backend.models.models import Channel
                    result = await self.db.execute(
                        select(Channel).where(Channel.epg_id == channel_id_in_xml)
                    )
                    scalars = await result.scalars()
                    channel = scalars.first()
                    self.channel_cache[channel_id_in_xml] = channel
                else:
                    channel = self.channel_cache[channel_id_in_xml]

                if channel:
                    from sqlalchemy import select
                    from src.backend.models.models import Program
                    check_stmt = select(Program).where(
                        Program.channel_id == channel.id,
                        Program.start_time == start_dt
                    )
                    existing = (await self.db.execute(check_stmt)).scalar_one_or_none()

                    if not existing:
                        new_program = Program(
                            channel_id=channel.id,
                            title=program_title,
                            description=program_desc,
                            start_time=start_dt,
                            end_time=stop_dt
                        )
                        self.db.add(new_program)
                        channels_updated += 1
                        if channels_updated >= 2000:
                            break
            
            # Update success status
            from datetime import datetime
            await repo.update_import_status(source_id, "success", "Import completed")
            await self.db.commit()
            return channels_updated

        except Exception as e:
            await self.db.rollback()
            await repo.update_import_status(source_id, "failed", str(e))
            raise e
