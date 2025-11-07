"""
Test Bedrock Agent with Action Groups
Verify it's using tools to fetch real-time data
"""

import boto3
import json
import os
import time
from dotenv import load_dotenv

load_dotenv('/Users/anhlam/aws-columbia-hackathon/backend/.env.local')

def test_agent_with_tools():
    """Test agent with various questions to verify tool usage"""
    
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_region = 'us-west-2'
    
    bedrock_agent_runtime = boto3.client(
        'bedrock-agent-runtime',
        region_name=aws_region,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )
    
    agent_id = "XXAP94U8GZ"
    agent_alias_id = "TSTALIASID"
    
    print("="*80)
    print("TESTING BEDROCK AGENT WITH ACTION GROUPS")
    print("="*80)
    
    # Test questions that should trigger tool usage
    test_questions = [
        {
            "question": "How is my posture right now?",
            "expected_tool": "getCurrentPostureStatus",
            "description": "Should fetch current posture data"
        },
        {
            "question": "Show me my posture events from today",
            "expected_tool": "getPostureHistory",
            "description": "Should fetch historical events"
        },
        {
            "question": "What should I do to improve my posture?",
            "expected_tool": "getPersonalizedRecommendations",
            "description": "Should generate recommendations"
        },
        {
            "question": "Am I slouching? Give me specific advice.",
            "expected_tool": "multiple",
            "description": "Should use multiple tools"
        }
    ]
    
    for idx, test in enumerate(test_questions, 1):
        print(f"\n{'='*80}")
        print(f"TEST {idx}: {test['description']}")
        print(f"{'='*80}")
        print(f"Question: \"{test['question']}\"")
        print(f"Expected to use: {test['expected_tool']}")
        print(f"\n⏳ Sending request to agent...")
        
        try:
            # Create new session for each test
            session_id = f"test-session-{int(time.time())}"
            
            # Invoke agent
            response = bedrock_agent_runtime.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=session_id,
                inputText=test['question'],
                enableTrace=True
            )
            
            # Process response
            full_response = ""
            tool_usage_detected = False
            tools_used = []
            trace_info = []
            
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        full_response += chunk['bytes'].decode('utf-8')
                
                if 'trace' in event:
                    trace = event['trace']['trace']
                    
                    # Check for action group invocation
                    if 'orchestrationTrace' in trace:
                        orch_trace = trace['orchestrationTrace']
                        
                        # Check for invocation input
                        if 'invocationInput' in orch_trace:
                            inv_input = orch_trace['invocationInput']
                            if 'actionGroupInvocationInput' in inv_input:
                                action_info = inv_input['actionGroupInvocationInput']
                                api_path = action_info.get('apiPath', 'unknown')
                                action_group = action_info.get('actionGroupName', 'unknown')
                                
                                tool_usage_detected = True
                                tools_used.append(api_path)
                                
                                trace_info.append({
                                    'type': 'invocation',
                                    'action_group': action_group,
                                    'api_path': api_path,
                                    'parameters': action_info.get('parameters', [])
                                })
                        
                        # Check for observation (tool response)
                        if 'observation' in orch_trace:
                            obs = orch_trace['observation']
                            if 'actionGroupInvocationOutput' in obs:
                                output = obs['actionGroupInvocationOutput']
                                trace_info.append({
                                    'type': 'observation',
                                    'text': output.get('text', '')[:200]  # First 200 chars
                                })
            
            # Display results
            print(f"\n✅ Response received!")
            print(f"\n📊 TOOL USAGE:")
            if tool_usage_detected:
                print(f"   ✓ Tools were used: {', '.join(set(tools_used))}")
                print(f"   ✓ Total tool calls: {len(tools_used)}")
            else:
                print(f"   ✗ NO TOOLS DETECTED - Agent may not be using tools correctly")
            
            print(f"\n💬 AGENT RESPONSE:")
            print(f"   {full_response}")
            
            if trace_info:
                print(f"\n🔍 TRACE DETAILS:")
                for trace_item in trace_info:
                    if trace_item['type'] == 'invocation':
                        print(f"   → Tool: {trace_item['api_path']}")
                        if trace_item.get('parameters'):
                            print(f"     Parameters: {trace_item['parameters']}")
                    elif trace_item['type'] == 'observation':
                        print(f"   ← Result: {trace_item['text'][:100]}...")
            
            # Verify tool usage
            if tool_usage_detected:
                print(f"\n✅ TEST PASSED: Agent successfully used tools!")
            else:
                print(f"\n⚠️  TEST FAILED: Agent did not use tools")
        
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
        
        # Wait between tests
        if idx < len(test_questions):
            print(f"\n⏳ Waiting 5 seconds before next test...")
            time.sleep(5)
    
    print(f"\n{'='*80}")
    print("TESTING COMPLETE")
    print(f"{'='*80}")


if __name__ == "__main__":
    test_agent_with_tools()

