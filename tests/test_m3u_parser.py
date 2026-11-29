from src.backend.services.m3u.parser import M3UParser, M3UChannel

def test_m3u_parser_basic():
    content = """
#EXTM3U
#EXTINF:-1 tvg-id="CH1" tvg-logo="logo1" group-title="Group1",Channel 1
http://example.com/stream1.m3u8
#EXTINF:-1 tvg-id="CH2" tvg-logo="logo2" group-title="Group2",Channel 2
http://example.com/stream2.m3u8
"""
    parser = M3UParser(content)
    channels = parser.parse()
    
    assert len(channels) == 2
    assert channels[0].name == "Channel 1"
    assert channels[0].url == "http://example.com/stream1.m3u8"
    assert channels[0].group == "Group1"
    assert channels[0].epg_id == "CH1"
    assert channels[0].logo == "logo1"
    
    assert channels[1].name == "Channel 2"
    assert channels[1].url == "http://example.com/stream2.m3u8"
    assert channels[1].group == "Group2"
    assert channels[1].epg_id == "CH2"
    assert channels[1].logo == "logo2"

def test_m3u_parser_no_metadata():
    content = """
#EXTM3U
#EXTINF:-1,Channel 1
http://example.com/stream1.m3u8
"""
    parser = M3UParser(content)
    channels = parser.parse()
    
    assert len(channels) == 1
    assert channels[0].name == "Channel 1"
    assert channels[0].url == "http://example.com/stream1.m3u8"
    assert channels[0].group is None
    assert channels[0].epg_id is None
