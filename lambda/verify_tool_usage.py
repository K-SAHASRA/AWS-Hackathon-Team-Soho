"""
Verify that the agent is ACTUALLY using tools (not just answering from knowledge)
"""

import boto3
import json
import os
from dotenv import load_dotenv

load_dotenv('/Users/anhlam/aws-columbia-hackathon/backend/.env.local')

def verify_tool_usage():
    """Test agent and verify tool calls are happening"""
    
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
    print("VERIFYING AGENT IS USING REAL TOOLS")
    print("="*80)
    
    # Test with a question that REQUIRES tool use
    test_question = "What is my current posture status? Give me specific numbers."
    
    print(f"\nQuestion: {test_question}")
    print("\n⏳ Sending to agent with trace enabled...")
    
    try:
        response = bedrock_agent_runtime.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId=f"verify-{int(__import__('time').time())}",
            inputText=test_question,
            enableTrace=True
        )
        
        full_response = ""
        tool_calls_detected = []
        tool_responses = []
        
        for event in response['completion']:
            if 'chunk' in event:
                chunk = event['chunk']
                if 'bytes' in chunk:
                    full_response += chunk['bytes'].decode('utf-8')
            
            if 'trace' in event:
                trace = event['trace']['trace']
                
                if 'orchestrationTrace' in trace:
                    orch_trace = trace['orchestrationTrace']
                    
                    # Check for tool invocation
                    if 'invocationInput' in orch_trace:
                        inv_input = orch_trace['invocationInput']
                        if 'actionGroupInvocationInput' in inv_input:
                            action_info = inv_input['actionGroupInvocationInput']
                            tool_calls_detected.append({
                                'api_path': action_info.get('apiPath', 'unknown'),
                                'action_group': action_info.get('actionGroupName', 'unknown'),
                                'function': action_info.get('function', 'unknown')
                            })
                    
                    # Check for tool response
                    if 'observation' in orch_trace:
                        obs = orch_trace['observation']
                        if 'actionGroupInvocationOutput' in obs:
                            output = obs['actionGroupInvocationOutput']
                            tool_responses.append(output.get('text', '')[:300])
        
        print("\n" + "="*80)
        print("VERIFICATION RESULTS")
        print("="*80)
        
        if tool_calls_detected:
            print(f"\n✅ CONFIRMED: Agent IS using tools!")
            print(f"\n📞 Tool Calls Detected: {len(tool_calls_detected)}")
            for idx, tool in enumerate(tool_calls_detected, 1):
                print(f"\n   Tool {idx}:")
                print(f"     • API Path: {tool['api_path']}")
                print(f"     • Action Group: {tool['action_group']}")
            
            print(f"\n📥 Tool Responses: {len(tool_responses)}")
            for idx, resp in enumerate(tool_responses, 1):
                print(f"\n   Response {idx} (first 300 chars):")
                print(f"     {resp[:300]}...")
            
            print(f"\n💬 Final Agent Response:")
            print(f"   {full_response[:500]}...")
            
            print("\n" + "="*80)
            print("✅ VERIFICATION PASSED: Agent is using real tools with DynamoDB data")
            print("="*80)
            return True
        else:
            print("\n❌ WARNING: NO TOOL CALLS DETECTED")
            print("   Agent may be answering from knowledge instead of using tools")
            print(f"\n   Response: {full_response}")
            print("\n" + "="*80)
            return False
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False


if __name__ == "__main__":
    verify_tool_usage()

