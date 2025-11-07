"""
API endpoints for posture data and analytics
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
import logging
import boto3
import os
from collections import defaultdict
from .posture_data_helpers import merge_overlapping_events, merge_overlapping_by_direction

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/posture", tags=["posture"])


class PostureEvent(BaseModel):
    event_id: str
    type: str
    start_time: str
    end_time: str
    duration_s: int
    direction: Optional[str] = None


class PostureAnalytics(BaseModel):
    total_slouch_time_hours: float
    total_slouch_events: int
    pressure_imbalance_left_hours: float
    pressure_imbalance_right_hours: float
    total_pressure_imbalance_events: int
    long_sessions_count: int
    long_sessions_total_hours: float
    events_by_type: Dict[str, int]
    events_timeline: List[Dict[str, Any]]


def get_dynamodb_client():
    """Get DynamoDB client"""
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_region = os.getenv('AWS_REGION', 'us-west-2')
    
    return boto3.client(
        'dynamodb',
        region_name=aws_region,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )


def parse_dynamodb_item(item: Dict) -> PostureEvent:
    """Parse DynamoDB item to PostureEvent"""
    return PostureEvent(
        event_id=item['event_id']['S'],
        type=item['type']['S'],
        start_time=item['start_time']['S'],
        end_time=item['end_time']['S'],
        duration_s=int(item['duration_s']['N']),
        direction=item.get('direction', {}).get('S')
    )


@router.get("/events", response_model=List[PostureEvent])
async def get_posture_events(limit: int = 100):
    """
    Get all posture events from DynamoDB
    """
    try:
        dynamodb = get_dynamodb_client()
        
        response = dynamodb.scan(
            TableName='PostureEvents',
            Limit=limit
        )
        
        events = [parse_dynamodb_item(item) for item in response.get('Items', [])]
        
        # Sort by start_time descending
        events.sort(key=lambda x: x.start_time, reverse=True)
        
        logger.info(f"Retrieved {len(events)} posture events")
        return events
        
    except Exception as e:
        logger.error(f"Error fetching posture events: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics", response_model=PostureAnalytics)
async def get_posture_analytics():
    """
    Get aggregated posture analytics
    """
    try:
        dynamodb = get_dynamodb_client()
        
        response = dynamodb.scan(TableName='PostureEvents')
        items = response.get('Items', [])
        
        events = [parse_dynamodb_item(item) for item in items]
        
        # Deduplicate events by (start_time, end_time, type, direction)
        # Mock data has same events inserted multiple times with different event_ids
        unique_events = {}
        for event in events:
            # Create a unique key based on actual event data, not just ID
            key = f"{event.start_time}|{event.end_time}|{event.type}|{event.direction or 'none'}"
            if key not in unique_events:
                unique_events[key] = event
        
        events = list(unique_events.values())
        logger.info(f"Deduplicated from {len(items)} to {len(events)} unique events")
        
        # Convert to dict format for overlap merging
        events_dict = []
        for event in events:
            events_dict.append({
                'event_id': event.event_id,
                'type': event.type,
                'start_time': event.start_time,
                'end_time': event.end_time,
                'duration_s': event.duration_s,
                'direction': event.direction
            })
        
        # MERGE OVERLAPPING EVENTS - This fixes "41h in 24h" problem!
        total_slouch_hours = merge_overlapping_events(events_dict, "Slouch")
        pressure_left_hours = merge_overlapping_by_direction(events_dict, "Pressure Imbalance", "Left")
        pressure_right_hours = merge_overlapping_by_direction(events_dict, "Pressure Imbalance", "Right")
        
        # Count events
        slouch_count = sum(1 for e in events if e.type == "Slouch")
        pressure_imbalance_count = sum(1 for e in events if e.type == "Pressure Imbalance")
        
        events_by_type = defaultdict(int)
        long_sessions = []
        events_timeline = []
        
        # Long session threshold: 45 minutes = 2700 seconds
        LONG_SESSION_THRESHOLD = 2700
        
        for event in events:
            events_by_type[event.type] += 1
            
            # Check for long sessions
            if event.duration_s >= LONG_SESSION_THRESHOLD:
                long_sessions.append({
                    "event_id": event.event_id,
                    "start_time": event.start_time,
                    "duration_hours": event.duration_s / 3600,
                    "type": event.type
                })
            
            # Add to timeline
            events_timeline.append({
                "event_id": event.event_id,
                "type": event.type,
                "start_time": event.start_time,
                "end_time": event.end_time,
                "duration_hours": round(event.duration_s / 3600, 2),
                "direction": event.direction
            })
        
        # Sort timeline by start time
        events_timeline.sort(key=lambda x: x['start_time'])
        
        analytics = PostureAnalytics(
            total_slouch_time_hours=round(total_slouch_hours, 2),
            total_slouch_events=slouch_count,
            pressure_imbalance_left_hours=round(pressure_left_hours, 2),
            pressure_imbalance_right_hours=round(pressure_right_hours, 2),
            total_pressure_imbalance_events=pressure_imbalance_count,
            long_sessions_count=len(long_sessions),
            long_sessions_total_hours=round(sum(s['duration_hours'] for s in long_sessions), 2),
            events_by_type=dict(events_by_type),
            events_timeline=events_timeline
        )
        
        logger.info(f"✅ MERGED Analytics: {total_slouch_hours:.1f}h slouch, {pressure_left_hours + pressure_right_hours:.1f}h imbalance (from {len(events)} events)")
        return analytics
        
    except Exception as e:
        logger.error(f"Error calculating analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/raw-data")
async def get_raw_posture_data(limit: int = 50):
    """
    Get raw posture sensor data from PostureData table
    """
    try:
        dynamodb = get_dynamodb_client()
        
        response = dynamodb.scan(
            TableName='PostureData',
            Limit=limit
        )
        
        items = response.get('Items', [])
        
        # Convert DynamoDB format to cleaner JSON
        data = []
        for item in items:
            data.append({
                "timestamp": item['timestamp']['S'],
                "user_id": item.get('user_id', {}).get('S', 'unknown'),
                "status": item.get('status', {}).get('S', 'unknown'),
                "tilt_angle": float(item.get('tilt_angle', {}).get('N', 0)),
                "acceleration": {
                    "x": float(item['acceleration']['M']['x']['N']),
                    "y": float(item['acceleration']['M']['y']['N']),
                    "z": float(item['acceleration']['M']['z']['N'])
                },
                "pressure": {
                    "p1": float(item['pressure']['M']['p1']['N']),
                    "p2": float(item['pressure']['M']['p2']['N']),
                    "p3": float(item['pressure']['M']['p3']['N']),
                    "p4": float(item['pressure']['M']['p4']['N'])
                },
                "avg_pressure": float(item.get('avg_pressure', {}).get('N', 0)),
                "pressure_variance": float(item.get('pressure_variance', {}).get('N', 0))
            })
        
        # Sort by timestamp
        data.sort(key=lambda x: x['timestamp'], reverse=True)
        
        logger.info(f"Retrieved {len(data)} raw data points")
        return {"data": data, "count": len(data)}
        
    except Exception as e:
        logger.error(f"Error fetching raw data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

