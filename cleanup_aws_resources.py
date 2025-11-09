"""
AWS Resource Cleanup Script
Deletes all Bedrock Agents, Lambda functions, DynamoDB tables, and IAM roles
created for the Posture Monitor Hackathon project.
"""

import boto3
import os
from dotenv import load_dotenv
import time

load_dotenv('backend/.env.local')

# Initialize AWS clients
region = 'us-west-2'
bedrock_agent = boto3.client('bedrock-agent', region_name=region)
lambda_client = boto3.client('lambda', region_name=region)
dynamodb = boto3.client('dynamodb', region_name=region)
iam = boto3.client('iam', region_name=region)

print("\n" + "="*80)
print("🗑️  AWS RESOURCE CLEANUP - HACKATHON PROJECT")
print("="*80 + "\n")

# ============================================================================
# 1. DELETE BEDROCK AGENT
# ============================================================================
print("📋 Step 1: Deleting Bedrock Agent...")
print("-" * 80)

agent_id = os.getenv('BEDROCK_AGENT_ID')
agent_alias_id = os.getenv('BEDROCK_AGENT_ALIAS_ID')

if agent_id:
    try:
        # First, delete all agent aliases
        print(f"   🔍 Checking for agent aliases...")
        try:
            aliases_response = bedrock_agent.list_agent_aliases(agentId=agent_id)
            for alias in aliases_response.get('agentAliasSummaries', []):
                alias_id = alias['agentAliasId']
                print(f"   ⏳ Deleting alias: {alias_id}...")
                bedrock_agent.delete_agent_alias(
                    agentId=agent_id,
                    agentAliasId=alias_id
                )
                print(f"   ✅ Deleted alias: {alias_id}")
                time.sleep(2)
        except Exception as e:
            print(f"   ⚠️  No aliases found or error: {e}")
        
        # Delete action groups
        print(f"   🔍 Checking for action groups...")
        try:
            action_groups = bedrock_agent.list_agent_action_groups(agentId=agent_id, agentVersion='DRAFT')
            for ag in action_groups.get('actionGroupSummaries', []):
                ag_id = ag['actionGroupId']
                print(f"   ⏳ Deleting action group: {ag_id}...")
                bedrock_agent.delete_agent_action_group(
                    agentId=agent_id,
                    agentVersion='DRAFT',
                    actionGroupId=ag_id
                )
                print(f"   ✅ Deleted action group: {ag_id}")
                time.sleep(2)
        except Exception as e:
            print(f"   ⚠️  No action groups found or error: {e}")
        
        # Delete the agent
        print(f"   ⏳ Deleting agent: {agent_id}...")
        bedrock_agent.delete_agent(agentId=agent_id)
        print(f"   ✅ Deleted Bedrock Agent: {agent_id}")
    except Exception as e:
        print(f"   ❌ Error deleting Bedrock Agent: {e}")
else:
    print("   ⚠️  No BEDROCK_AGENT_ID found in environment")

print()

# ============================================================================
# 2. DELETE LAMBDA FUNCTIONS
# ============================================================================
print("📋 Step 2: Deleting Lambda Functions...")
print("-" * 80)

lambda_functions = [
    'postureMonitorTools',
    'processPostureData',
    'posture-tools',
    'posture-data-processor'
]

for func_name in lambda_functions:
    try:
        print(f"   ⏳ Deleting Lambda function: {func_name}...")
        lambda_client.delete_function(FunctionName=func_name)
        print(f"   ✅ Deleted Lambda: {func_name}")
        time.sleep(1)
    except lambda_client.exceptions.ResourceNotFoundException:
        print(f"   ⚠️  Lambda not found: {func_name}")
    except Exception as e:
        print(f"   ❌ Error deleting {func_name}: {e}")

print()

# ============================================================================
# 3. DELETE DYNAMODB TABLES
# ============================================================================
print("📋 Step 3: Deleting DynamoDB Tables...")
print("-" * 80)

dynamodb_tables = [
    'PostureEvents',
    'PostureData'
]

for table_name in dynamodb_tables:
    try:
        print(f"   ⏳ Deleting DynamoDB table: {table_name}...")
        dynamodb.delete_table(TableName=table_name)
        print(f"   ✅ Deleted DynamoDB table: {table_name}")
        time.sleep(2)
    except dynamodb.exceptions.ResourceNotFoundException:
        print(f"   ⚠️  Table not found: {table_name}")
    except Exception as e:
        print(f"   ❌ Error deleting {table_name}: {e}")

print()

# ============================================================================
# 4. DELETE IAM ROLES
# ============================================================================
print("📋 Step 4: Deleting IAM Roles...")
print("-" * 80)

iam_roles = [
    'PostureMonitorBedrockAgentRole',
    'postureMonitorToolsRole',
    'postureMonitorToolsRole-dev',
    'processPostureDataRole'
]

for role_name in iam_roles:
    try:
        print(f"   🔍 Detaching policies from role: {role_name}...")
        
        # Detach all managed policies
        try:
            attached_policies = iam.list_attached_role_policies(RoleName=role_name)
            for policy in attached_policies['AttachedPolicies']:
                print(f"      ⏳ Detaching policy: {policy['PolicyName']}...")
                iam.detach_role_policy(
                    RoleName=role_name,
                    PolicyArn=policy['PolicyArn']
                )
        except Exception as e:
            print(f"      ⚠️  Error detaching policies: {e}")
        
        # Delete inline policies
        try:
            inline_policies = iam.list_role_policies(RoleName=role_name)
            for policy_name in inline_policies['PolicyNames']:
                print(f"      ⏳ Deleting inline policy: {policy_name}...")
                iam.delete_role_policy(
                    RoleName=role_name,
                    PolicyName=policy_name
                )
        except Exception as e:
            print(f"      ⚠️  Error deleting inline policies: {e}")
        
        # Delete the role
        print(f"   ⏳ Deleting IAM role: {role_name}...")
        iam.delete_role(RoleName=role_name)
        print(f"   ✅ Deleted IAM role: {role_name}")
        time.sleep(1)
        
    except iam.exceptions.NoSuchEntityException:
        print(f"   ⚠️  Role not found: {role_name}")
    except Exception as e:
        print(f"   ❌ Error deleting {role_name}: {e}")

print()

# ============================================================================
# 5. SUMMARY
# ============================================================================
print("="*80)
print("✅ CLEANUP COMPLETE!")
print("="*80)
print("""
All resources have been deleted:
  ✅ Bedrock Agent and aliases
  ✅ Lambda functions (tools and data processor)
  ✅ DynamoDB tables (PostureEvents and PostureData)
  ✅ IAM roles and policies

Your AWS account is now clean! 🎉

Note: If any resources failed to delete, you can manually check and delete them
in the AWS Console or run this script again.
""")

