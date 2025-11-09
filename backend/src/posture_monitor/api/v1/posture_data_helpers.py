"""
Helper functions for posture data analysis
"""

from datetime import datetime
from typing import List, Dict, Any


def merge_overlapping_events(events: List[Dict[str, Any]], event_type: str) -> float:
    """
    Merge overlapping time periods to get actual time spent in a state.
    
    For example, if you have:
    - Event 1: 10:00-12:00 (2 hours)
    - Event 2: 11:00-13:00 (2 hours)
    
    Instead of counting 4 hours, we merge to get 3 hours (10:00-13:00)
    """
    
    # Filter events by type
    type_events = [e for e in events if e.get('type') == event_type]
    
    if not type_events:
        return 0.0
    
    # Convert to time intervals
    intervals = []
    for event in type_events:
        try:
            start = datetime.fromisoformat(event['start_time'].replace('Z', '+00:00'))
            end = datetime.fromisoformat(event['end_time'].replace('Z', '+00:00'))
            intervals.append((start, end, event.get('direction')))
        except (ValueError, KeyError):
            continue
    
    if not intervals:
        return 0.0
    
    # Sort by start time
    intervals.sort(key=lambda x: x[0])
    
    # Merge overlapping intervals
    merged = []
    current_start, current_end, current_direction = intervals[0]
    
    for start, end, direction in intervals[1:]:
        if start <= current_end:
            # Overlapping - extend the current interval
            current_end = max(current_end, end)
        else:
            # Non-overlapping - save current and start new
            merged.append((current_start, current_end, current_direction))
            current_start, current_end, current_direction = start, end, direction
    
    # Don't forget the last interval
    merged.append((current_start, current_end, current_direction))
    
    # Calculate total time
    total_hours = sum((end - start).total_seconds() / 3600 for start, end, _ in merged)
    
    return total_hours


def merge_overlapping_by_direction(events: List[Dict[str, Any]], event_type: str, direction: str) -> float:
    """
    Merge overlapping events for a specific type and direction
    """
    
    # Filter events
    filtered_events = [
        e for e in events 
        if e.get('type') == event_type and e.get('direction') == direction
    ]
    
    if not filtered_events:
        return 0.0
    
    # Convert to time intervals
    intervals = []
    for event in filtered_events:
        try:
            start = datetime.fromisoformat(event['start_time'].replace('Z', '+00:00'))
            end = datetime.fromisoformat(event['end_time'].replace('Z', '+00:00'))
            intervals.append((start, end))
        except (ValueError, KeyError):
            continue
    
    if not intervals:
        return 0.0
    
    # Sort and merge
    intervals.sort()
    merged = []
    current_start, current_end = intervals[0]
    
    for start, end in intervals[1:]:
        if start <= current_end:
            current_end = max(current_end, end)
        else:
            merged.append((current_start, current_end))
            current_start, current_end = start, end
    
    merged.append((current_start, current_end))
    
    # Calculate total
    total_hours = sum((end - start).total_seconds() / 3600 for start, end in merged)
    
    return total_hours


