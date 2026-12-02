import pytest
from unittest.mock import AsyncMock, MagicMock
from src.backend.services.epg.epg_service import EPGService
from src.backend.models.models import Channel
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

@pytest.mark.asyncio
async def test_import_xmltv_success():
    # Setup
    mock_db = AsyncMock(spec=AsyncSession)
    service = EPGService(mock_db)

    # Mock XMLTV content
    xml_content = '<tt-scrob xmlns="http://www.tvaach.org/dtd/tt-scrob.dtd"><program start="20231027120000" stop="20231027130000" channel="channel_1"><title>Test Program</title><desc>Test Description</desc></program></tt-scrob>'
    url = "http://example.com/epg.xml"

    # Mocking the channel lookup
    mock_channel = MagicMock(spec=Channel)
    mock_channel.id = 1
    mock_channel.epg_id = "channel_1"

    # Mock DB execution
    from sqlalchemy import select
    mock_result_channel = AsyncMock()
    mock_scalars = MagicMock()
    mock_scalars.first.return_value = mock_channel
    mock_result_channel.scalars.return_value = mock_scalars

    mock_result_program = MagicMock()
    mock_result_program.scalar_one_or_none.return_value = None

    mock_db.execute.side_effect = [mock_result_channel, mock_result_program]

    from unittest.mock import patch
    with patch("httpx.AsyncClient.get") as mock_get:
        mock_get.return_value = AsyncMock(status_code=200, text=xml_content)

        # Execute
        channels_updated = await service.import_xmltv(url)
        print(f"DEBUG: channels_updated={channels_updated}")

        # Verify
        assert channels_updated == 1
        mock_db.commit.assert_called_once()

@pytest.mark.asyncio
async def test_import_xmltv_failure():
    # Setup
    mock_db = AsyncMock(spec=AsyncSession)
    service = EPGService(mock_db)
    url = "http://example.com/error_epg.xml"

    # Mock httpx error
    from unittest.mock import patch
    with patch("httpx.AsyncClient.get") as mock_get:
        mock_get.return_value = AsyncMock(status_code=404)

        # Execute & Verify
        with pytest.raises(Exception, match="Failed to fetch EPG: 404"):
            await service.import_xmltv(url)
