"""
AWS Lambda function for Bedrock Agent Action Groups
Implements Phase 1 tools for Posture Coach Agent
"""

import json
import boto3
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any
from collections import defaultdict

# Initialize DynamoDB client
dynamodb = boto3.client('dynamodb', region_name=os.environ.get('AWS_REGION', 'us-west-2'))

def lambda_handler(event, context):
    """
    Main Lambda handler for Bedrock Agent Action Groups
    Routes to appropriate tool based on apiPath
    """
    print(f"Received event: {json.dumps(event)}")
    
    # Extract action group, api path, and parameters
    agent = event.get('agent', '')
    api_path = event.get('apiPath', '')
    parameters = event.get('parameters', [])
    request_body = event.get('requestBody', {})
    
    # Convert parameters list to dict
    params = {}
    if parameters:
        for param in parameters:
            params[param.get('name')] = param.get('value')
    
    # Route to appropriate tool
    try:
        if api_path == '/current-status':
            result = get_current_posture_status(params)
        elif api_path == '/history':
            result = get_posture_history(params)
        elif api_path == '/recommendations':
            result = get_personalized_recommendations(params)
        else:
            result = {
                'error': f'Unknown API path: {api_path}',
                'available_paths': ['/current-status', '/history', '/recommendations']
            }
        
        # Return response in Bedrock Agent format
        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event.get('actionGroup', ''),
                'apiPath': api_path,
                'httpMethod': event.get('httpMethod', 'GET'),
                'httpStatusCode': 200,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps(result)
                    }
                }
            }
        }
    
    except Exception as e:
        print(f"Error processing request: {str(e)}")
        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event.get('actionGroup', ''),
                'apiPath': api_path,
                'httpMethod': event.get('httpMethod', 'GET'),
                'httpStatusCode': 500,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({
                            'error': str(e),
                            'message': 'Failed to process request'
                        })
                    }
                }
            }
        }


def get_current_posture_status(params: Dict) -> Dict:
    """
    Tool 1: Get Current Posture Status
    Retrieves the most recent posture data (optimized for real-time streaming)
    """
    print(f"Getting current posture status with params: {params}")
    
    time_window_minutes = int(params.get('time_window_minutes', 5))
    
    try:
        # Calculate time window for filtering recent data
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        time_threshold = now - timedelta(minutes=time_window_minutes)
        time_threshold_str = time_threshold.isoformat() + 'Z'
        
        # Query recent data only - much faster than scanning entire table
        # Using scan with filter for now, but should use Query with GSI for production
        response = dynamodb.scan(
            TableName='PostureData',
            FilterExpression='#ts > :time_threshold',
            ExpressionAttributeNames={
                '#ts': 'timestamp'
            },
            ExpressionAttributeValues={
                ':time_threshold': {'S': time_threshold_str}
            },
            Limit=50  # Limit to recent 50 records
        )
        
        items = response.get('Items', [])
        
        if not items:
            # If no data in time window, get the absolute latest
            print(f"No data in last {time_window_minutes} minutes, fetching latest available")
            response = dynamodb.scan(
                TableName='PostureData',
                Limit=10
            )
            items = response.get('Items', [])
            print(f"Fallback found {len(items)} items")
        
        if not items:
            return {
                'current_status': 'no_data',
                'message': 'No posture data available in database',
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }
        
        # Get the most recent item (sort by timestamp)
        sorted_items = sorted(items, key=lambda x: x.get('timestamp', {}).get('S', ''), reverse=True)
        latest = sorted_items[0]
        
        # Parse the data
        status = latest.get('status', {}).get('S', 'unknown')
        timestamp_str = latest.get('timestamp', {}).get('S', '')
        
        # Calculate age of data
        try:
            data_time = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            age_minutes = (datetime.now(data_time.tzinfo) - data_time).total_seconds() / 60
            print(f"Data age: {age_minutes:.1f} minutes")
        except Exception as e:
            print(f"Could not calculate data age: {e}")
            age_minutes = 0
        
        tilt_angle = float(latest.get('tilt_angle', {}).get('N', 0))
        
        # Get pressure data
        pressure_map = latest.get('pressure', {}).get('M', {})
        pressure = {
            'p1': float(pressure_map.get('p1', {}).get('N', 0)),
            'p2': float(pressure_map.get('p2', {}).get('N', 0)),
            'p3': float(pressure_map.get('p3', {}).get('N', 0)),
            'p4': float(pressure_map.get('p4', {}).get('N', 0))
        }
        
        # Get acceleration data
        accel_map = latest.get('acceleration', {}).get('M', {})
        acceleration = {
            'x': float(accel_map.get('x', {}).get('N', 0)),
            'y': float(accel_map.get('y', {}).get('N', 0)),
            'z': float(accel_map.get('z', {}).get('N', 0))
        }
        
        # Calculate duration in current state (simplified - in production would track state changes)
        duration_minutes = 5  # Placeholder
        
        # Determine alert level
        alert_level = 'none'
        if status == 'slouch' and tilt_angle > 20:
            alert_level = 'warning'
        elif status == 'slouch' and tilt_angle > 30:
            alert_level = 'critical'
        
        # Add data freshness info
        data_freshness = "current" if age_minutes < 5 else f"from {age_minutes:.0f} minutes ago"
        
        return {
            'current_status': status,
            'duration_in_current_state_minutes': duration_minutes,
            'current_pressure': pressure,
            'current_acceleration': acceleration,
            'tilt_angle': tilt_angle,
            'timestamp': timestamp_str,
            'data_age_minutes': round(age_minutes, 1),
            'alert_level': alert_level,
            'message': f'Posture is {status} with tilt angle of {tilt_angle:.1f} degrees (data {data_freshness})'
        }
    
    except Exception as e:
        print(f"Error getting current status: {str(e)}")
        return {
            'error': str(e),
            'current_status': 'error',
            'message': 'Failed to retrieve current posture data'
        }


def get_posture_history(params: Dict) -> Dict:
    """
    Tool 2: Get Posture History
    Retrieves historical posture events (optimized for large datasets)
    """
    print(f"Getting posture history with params: {params}")
    
    limit = int(params.get('limit', 50))
    event_types = params.get('event_types', '').split(',') if params.get('event_types') else None
    
    # Time-based filtering for recent history (default: last 24 hours)
    time_window_hours = int(params.get('time_window_hours', 24))
    
    try:
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        time_threshold = now - timedelta(hours=time_window_hours)
        time_threshold_str = time_threshold.isoformat() + 'Z'
        
        # Filter for recent events only - critical for large streaming datasets
        response = dynamodb.scan(
            TableName='PostureEvents',
            FilterExpression='start_time > :time_threshold',
            ExpressionAttributeValues={
                ':time_threshold': {'S': time_threshold_str}
            },
            Limit=min(limit * 2, 100)  # Get extra to account for filtering
        )
        
        items = response.get('Items', [])
        
        # Parse events
        events = []
        for item in items:
            event_type = item.get('type', {}).get('S', '')
            
            # Filter by event type if specified
            if event_types and event_type not in event_types:
                continue
            
            duration_s = int(item.get('duration_s', {}).get('N', 0))
            duration_hours = round(duration_s / 3600, 2)
            
            event = {
                'event_id': item.get('event_id', {}).get('S', ''),
                'type': event_type,
                'start_time': item.get('start_time', {}).get('S', ''),
                'end_time': item.get('end_time', {}).get('S', ''),
                'duration_hours': duration_hours,
                'duration_minutes': round(duration_s / 60, 0)
            }
            
            # Add direction if present
            if 'direction' in item:
                event['direction'] = item['direction'].get('S', '')
            
            events.append(event)
        
        # Sort by start_time (most recent first)
        events.sort(key=lambda x: x['start_time'], reverse=True)
        
        # Calculate date range
        if events:
            date_range = {
                'start': events[-1]['start_time'],
                'end': events[0]['start_time']
            }
        else:
            now = datetime.utcnow().isoformat()
            date_range = {'start': now, 'end': now}
        
        return {
            'events': events[:limit],
            'total_count': len(events),
            'date_range': date_range,
            'message': f'Found {len(events)} posture events'
        }
    
    except Exception as e:
        print(f"Error getting posture history: {str(e)}")
        return {
            'error': str(e),
            'events': [],
            'total_count': 0,
            'message': 'Failed to retrieve posture history'
        }


def get_personalized_recommendations(params: Dict) -> Dict:
    """
    Tool 3: Get Personalized Recommendations
    Generates recommendations based on current/recent posture data
    """
    print(f"Getting recommendations with params: {params}")
    
    focus_area = params.get('focus_area', 'all')
    time_context = params.get('time_context', 'now')
    
    try:
        # Get current status
        current = get_current_posture_status({'time_window_minutes': 5})
        
        # Get recent history
        history = get_posture_history({'limit': 10})
        
        # Analyze and generate recommendations
        immediate_actions = []
        exercises = []
        ergonomic_adjustments = []
        
        current_status = current.get('current_status', 'unknown')
        tilt_angle = current.get('tilt_angle', 0)
        
        # Generate immediate actions based on current status
        if current_status == 'slouch' or tilt_angle > 20:
            immediate_actions.append({
                'priority': 'high',
                'action': 'Sit upright and align your spine with the backrest',
                'reason': f'You are currently slouching with a {tilt_angle:.1f}° forward tilt',
                'expected_benefit': 'Reduces lower back strain and improves breathing'
            })
            
            immediate_actions.append({
                'priority': 'medium',
                'action': 'Take a 5-minute standing break',
                'reason': 'Prolonged slouching detected',
                'expected_benefit': 'Relieves pressure on spine and improves circulation'
            })
        
        # Analyze history for patterns
        events = history.get('events', [])
        slouch_count = sum(1 for e in events if e['type'] == 'Slouch')
        imbalance_count = sum(1 for e in events if e['type'] == 'Pressure Imbalance')
        
        if slouch_count > 5 or focus_area in ['slouch', 'all']:
            exercises.extend([
                {
                    'name': 'Chin Tucks',
                    'description': 'Pull your chin straight back, hold for 5 seconds, repeat 10 times',
                    'duration_minutes': 2,
                    'frequency': 'Every 2 hours'
                },
                {
                    'name': 'Shoulder Blade Squeezes',
                    'description': 'Squeeze shoulder blades together, hold for 5 seconds, repeat 10 times',
                    'duration_minutes': 2,
                    'frequency': 'Every hour'
                },
                {
                    'name': 'Cat-Cow Stretch',
                    'description': 'Alternate between arching and rounding your back while seated',
                    'duration_minutes': 3,
                    'frequency': 'Every 2 hours'
                }
            ])
        
        if imbalance_count > 3 or focus_area in ['imbalance', 'all']:
            ergonomic_adjustments.extend([
                {
                    'item': 'Chair Height',
                    'current_issue': 'Pressure imbalance detected - uneven weight distribution',
                    'suggested_adjustment': 'Adjust chair so feet are flat on floor and thighs parallel to ground'
                },
                {
                    'item': 'Monitor Position',
                    'current_issue': 'Leaning pattern observed',
                    'suggested_adjustment': 'Center monitor directly in front of you at eye level'
                },
                {
                    'item': 'Lumbar Support',
                    'current_issue': 'Slouching pattern',
                    'suggested_adjustment': 'Use lumbar cushion or adjust chair backrest to support lower back curve'
                }
            ])
        
        # Break schedule recommendation
        break_schedule = {
            'recommended_interval_minutes': 45,
            'break_duration_minutes': 5,
            'next_break_in_minutes': 30,
            'reason': 'Based on your sitting patterns, regular breaks will help prevent prolonged poor posture'
        }
        
        return {
            'immediate_actions': immediate_actions,
            'exercises': exercises,
            'ergonomic_adjustments': ergonomic_adjustments,
            'break_schedule': break_schedule,
            'message': f'Generated {len(immediate_actions)} immediate actions, {len(exercises)} exercises, and {len(ergonomic_adjustments)} ergonomic adjustments',
            'summary': f'Based on your current {current_status} posture and recent history, focus on maintaining upright posture and taking regular breaks.'
        }
    
    except Exception as e:
        print(f"Error generating recommendations: {str(e)}")
        return {
            'error': str(e),
            'immediate_actions': [],
            'exercises': [],
            'ergonomic_adjustments': [],
            'message': 'Failed to generate recommendations'
        }


# For local testing
if __name__ == "__main__":
    # Test events
    test_event_current = {
        'agent': 'PostureCoachAgent',
        'apiPath': '/current-status',
        'httpMethod': 'GET',
        'parameters': [
            {'name': 'time_window_minutes', 'value': '5'}
        ]
    }
    
    test_event_history = {
        'agent': 'PostureCoachAgent',
        'apiPath': '/history',
        'httpMethod': 'GET',
        'parameters': [
            {'name': 'limit', 'value': '10'}
        ]
    }
    
    test_event_recommendations = {
        'agent': 'PostureCoachAgent',
        'apiPath': '/recommendations',
        'httpMethod': 'POST',
        'parameters': [
            {'name': 'focus_area', 'value': 'all'},
            {'name': 'time_context', 'value': 'now'}
        ]
    }
    
    print("Testing current status...")
    result = lambda_handler(test_event_current, None)
    print(json.dumps(result, indent=2))

