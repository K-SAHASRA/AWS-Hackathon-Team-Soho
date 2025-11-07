"""
Configure Bedrock Agent with Action Groups for Posture Tools
"""

import boto3
import json
import os
import time
from dotenv import load_dotenv

load_dotenv('/Users/anhlam/aws-columbia-hackathon/backend/.env.local')

def configure_action_groups():
    """Add Action Groups to existing Bedrock Agent"""
    
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_region = 'us-west-2'
    
    bedrock_agent = boto3.client(
        'bedrock-agent',
        region_name=aws_region,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )
    
    sts = boto3.client(
        'sts',
        region_name=aws_region,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )
    
    account_id = sts.get_caller_identity()['Account']
    agent_id = "XXAP94U8GZ"  # Your PostureCoachAgent ID
    function_arn = f"arn:aws:lambda:{aws_region}:{account_id}:function:posture-tools-function"
    
    print("="*80)
    print("CONFIGURING BEDROCK AGENT ACTION GROUPS")
    print("="*80)
    print(f"Agent ID: {agent_id}")
    print(f"Lambda ARN: {function_arn}")
    
    # Read OpenAPI schema
    with open('/Users/anhlam/aws-columbia-hackathon/lambda/posture_tools/openapi_schema.json', 'r') as f:
        openapi_schema = f.read()
    
    # Step 1: Create/Update Action Group
    action_group_name = "posture-tools"
    
    print(f"\n1️⃣  Creating Action Group: {action_group_name}")
    
    try:
        # Try to create action group
        response = bedrock_agent.create_agent_action_group(
            agentId=agent_id,
            agentVersion='DRAFT',
            actionGroupName=action_group_name,
            description='Tools for accessing real-time posture data and generating recommendations',
            actionGroupExecutor={
                'lambda': function_arn
            },
            apiSchema={
                'payload': openapi_schema
            },
            actionGroupState='ENABLED'
        )
        
        action_group_id = response['agentActionGroup']['actionGroupId']
        print(f"✅ Created Action Group!")
        print(f"   Action Group ID: {action_group_id}")
        
    except bedrock_agent.exceptions.ConflictException:
        print("ℹ️  Action Group already exists, listing to find ID...")
        
        # List action groups to find the existing one
        response = bedrock_agent.list_agent_action_groups(
            agentId=agent_id,
            agentVersion='DRAFT'
        )
        
        action_group = None
        for ag in response.get('actionGroupSummaries', []):
            if ag['actionGroupName'] == action_group_name:
                action_group = ag
                break
        
        if action_group:
            action_group_id = action_group['actionGroupId']
            print(f"ℹ️  Found existing Action Group ID: {action_group_id}")
            
            # Update the action group
            print("\n2️⃣  Updating Action Group...")
            response = bedrock_agent.update_agent_action_group(
                agentId=agent_id,
                agentVersion='DRAFT',
                actionGroupId=action_group_id,
                actionGroupName=action_group_name,
                description='Tools for accessing real-time posture data and generating recommendations',
                actionGroupExecutor={
                    'lambda': function_arn
                },
                apiSchema={
                    'payload': openapi_schema
                },
                actionGroupState='ENABLED'
            )
            print("✅ Updated Action Group!")
        else:
            print("❌ Could not find or create action group")
            return False
    
    # Step 2: Prepare agent to apply changes
    print("\n3️⃣  Preparing agent (applying changes)...")
    time.sleep(3)
    
    try:
        bedrock_agent.prepare_agent(agentId=agent_id)
        print("✅ Agent preparation initiated")
        
        # Wait for agent to be prepared
        print("⏳ Waiting for agent to be ready...")
        time.sleep(10)
        
        # Check agent status
        agent_response = bedrock_agent.get_agent(agentId=agent_id)
        agent_status = agent_response['agent']['agentStatus']
        print(f"   Agent status: {agent_status}")
        
    except Exception as e:
        print(f"⚠️  Preparation warning: {e}")
    
    # Step 3: Update agent alias
    print("\n4️⃣  Updating agent alias...")
    alias_id = "TSTALIASID"
    
    try:
        bedrock_agent.update_agent_alias(
            agentId=agent_id,
            agentAliasId=alias_id,
            agentAliasName="AgentTestAlias",
            description="Test alias with action groups",
            routingConfiguration=[
                {
                    'agentVersion': 'DRAFT'
                }
            ]
        )
        print("✅ Updated agent alias")
    except Exception as e:
        print(f"⚠️  Alias update warning: {e}")
    
    print("\n" + "="*80)
    print("✅ ACTION GROUP CONFIGURATION COMPLETE!")
    print("="*80)
    print(f"Agent ID: {agent_id}")
    print(f"Action Group: {action_group_name}")
    print(f"Lambda Function: {function_arn}")
    print("\nTools Available:")
    print("  • Get Current Posture Status")
    print("  • Get Posture History")
    print("  • Get Personalized Recommendations")
    print("="*80)
    
    return True


if __name__ == "__main__":
    configure_action_groups()

