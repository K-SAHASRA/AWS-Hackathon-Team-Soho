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
    Analyzes recent posture events to determine current state
    """
    print(f"Getting current posture status with params: {params}")
    
    time_window_minutes = int(params.get('time_window_minutes', 5))
    
    try:
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        time_threshold = now - timedelta(minutes=time_window_minutes)
        time_threshold_str = time_threshold.isoformat() + 'Z'
        
        # Get recent events from PostureEvents (the REAL data source)
        response = dynamodb.scan(
            TableName='PostureEvents',
            FilterExpression='start_time > :time_threshold',
            ExpressionAttributeValues={
                ':time_threshold': {'S': time_threshold_str}
            },
            Limit=50
        )
        
        items = response.get('Items', [])
        
        # If no recent events, get the most recent ones
        if not items:
            print(f"No events in last {time_window_minutes} minutes, fetching recent events")
            response = dynamodb.scan(
                TableName='PostureEvents',
                Limit=20
            )
            items = response.get('Items', [])
        
        if not items:
            return {
                'current_status': 'no_data',
                'message': 'No posture events recorded yet',
                'timestamp': now.isoformat() + 'Z'
            }
        
        # Sort by start_time (most recent first)
        sorted_items = sorted(items, key=lambda x: x.get('start_time', {}).get('S', ''), reverse=True)
        
        # Analyze recent events
        slouch_events = []
        imbalance_events = []
        
        for item in sorted_items[:10]:  # Analyze last 10 events
            event_type = item.get('type', {}).get('S', '')
            start_time = item.get('start_time', {}).get('S', '')
            end_time = item.get('end_time', {}).get('S', '')
            duration_s = int(item.get('duration_s', {}).get('N', 0))
            
            try:
                start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
                
                # Check if event is currently active (end_time is recent)
                age_minutes = (datetime.now(end_dt.tzinfo) - end_dt).total_seconds() / 60
                
                if event_type == 'Slouch':
                    slouch_events.append({'duration_s': duration_s, 'age_minutes': age_minutes, 'end_time': end_time})
                elif event_type == 'Pressure Imbalance':
                    direction = item.get('direction', {}).get('S', 'Unknown')
                    imbalance_events.append({'duration_s': duration_s, 'age_minutes': age_minutes, 'direction': direction, 'end_time': end_time})
            except Exception as e:
                print(f"Error parsing event: {e}")
                continue
        
        # Determine current status based on most recent events
        most_recent = sorted_items[0]
        most_recent_type = most_recent.get('type', {}).get('S', '')
        most_recent_end = most_recent.get('end_time', {}).get('S', '')
        
        try:
            end_dt = datetime.fromisoformat(most_recent_end.replace('Z', '+00:00'))
            minutes_since_last = (datetime.now(end_dt.tzinfo) - end_dt).total_seconds() / 60
        except:
            minutes_since_last = 999
        
        # Determine current state
        if minutes_since_last < 2:
            # Recent event, likely still in that state
            current_status = 'slouching' if most_recent_type == 'Slouch' else 'pressure_imbalance'
            alert_level = 'warning'
        elif slouch_events and slouch_events[0]['age_minutes'] < 10:
            current_status = 'recently_slouched'
            alert_level = 'info'
        elif imbalance_events and imbalance_events[0]['age_minutes'] < 10:
            current_status = 'recently_imbalanced'
            alert_level = 'info'
        else:
            current_status = 'good'
            alert_level = 'none'
        
        # Summary stats - Use unique events only (deduplicate by end_time to avoid double-counting)
        unique_slouch = {}
        for e in slouch_events:
            key = e['end_time']
            if key not in unique_slouch or e['duration_s'] > unique_slouch[key]['duration_s']:
                unique_slouch[key] = e
        
        unique_imbalance = {}
        for e in imbalance_events:
            key = e['end_time']
            if key not in unique_imbalance or e['duration_s'] > unique_imbalance[key]['duration_s']:
                unique_imbalance[key] = e
        
        total_slouch_time = sum(e['duration_s'] for e in unique_slouch.values()) / 60  # in minutes
        total_imbalance_time = sum(e['duration_s'] for e in unique_imbalance.values()) / 60
        
        # Most common imbalance direction
        directions = [e['direction'] for e in unique_imbalance.values()]
        common_direction = max(set(directions), key=directions.count) if directions else 'None'
        
        # Update counts to reflect unique events
        slouch_events = list(unique_slouch.values())
        imbalance_events = list(unique_imbalance.values())
        
        return {
            'current_status': current_status,
            'alert_level': alert_level,
            'recent_slouch_events': len(slouch_events),
            'recent_imbalance_events': len(imbalance_events),
            'total_slouch_minutes': round(total_slouch_time, 1),
            'total_imbalance_minutes': round(total_imbalance_time, 1),
            'common_imbalance_direction': common_direction,
            'minutes_since_last_event': round(minutes_since_last, 1),
            'last_event_type': most_recent_type,
            'timestamp': now.isoformat() + 'Z',
            'message': f'Status: {current_status}. Found {len(slouch_events)} slouch and {len(imbalance_events)} imbalance events in recent activity.'
        }
    
    except Exception as e:
        print(f"Error getting current status: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'error': str(e),
            'current_status': 'error',
            'message': 'Failed to analyze posture events'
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

