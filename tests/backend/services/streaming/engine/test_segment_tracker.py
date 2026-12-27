import pytest
from src.backend.services.streaming.engine.segment_tracker import SegmentTracker

def test_segment_tracker_duplicate_detection():
    """Test that duplicate segments are correctly identified."""
    tracker = SegmentTracker(channel_id=1)
    segment_url = "http://example.com/segment1.ts"
    
    # First time: no anomaly
    anomalies = tracker.track_segment(segment_url)
    assert len(anomalies) == 0
    assert segment_url in tracker.seen_segments
    
    # Second time: duplicate anomaly
    anomalies = tracker.track_segment(segment_url)
    assert len(anomalies) == 1
    assert "Duplicate segment detected" in anomalies[0]

def test_segment_tracker_sequence_jump():
    """Test that sequence number jumps are correctly identified."""
    tracker = SegmentTracker(channel_id=1)
    
    # Initial sequence
    tracker.update_sequence_number(1)
    
    # Jump from 1 to 3
    anomalies = tracker.update_sequence_number(3)
    assert len(anomalies) == 1
    assert "Sequence jump detected: skipped 1 segments" in anomalies[0]

def test_segment_tracker_clear():
    """Test that clearing the tracker works correctly."""
    tracker = SegmentTracker(channel_id=1)
    tracker.track_segment("http://example.com/seg1.ts")
    
    tracker.clear()
    
    assert len(tracker.seen_segments) == 0
    assert len(tracker.history) == 0
    assert len(tracker.sequence_numbers) == 0

