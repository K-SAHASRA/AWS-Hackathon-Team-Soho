"""
Deploy Lambda function for Bedrock Agent Action Groups
"""

import boto3
import json
import os
import time
from dotenv import load_dotenv

load_dotenv('/Users/anhlam/aws-columbia-hackathon/backend/.env.local')

def deploy_lambda():
    """Deploy Lambda function and configure IAM role"""
    
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_region = 'us-west-2'
    
    lambda_client = boto3.client(
        'lambda',
        region_name=aws_region,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )
    
    iam = boto3.client(
        'iam',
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
    
    print("="*80)
    print("DEPLOYING POSTURE TOOLS LAMBDA FUNCTION")
    print("="*80)
    
    # Step 1: Create/Update IAM role for Lambda
    role_name = 'PostureToolsLambdaRole'
    role_arn = f'arn:aws:iam::{account_id}:role/{role_name}'
    
    print(f"\n1️⃣  Setting up IAM role: {role_name}")
    
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "Service": "lambda.amazonaws.com"
                },
                "Action": "sts:AssumeRole"
            }
        ]
    }
    
    try:
        iam.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description='Role for Posture Tools Lambda function'
        )
        print(f"✅ Created role: {role_name}")
        time.sleep(10)  # Wait for role to propagate
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"ℹ️  Role already exists: {role_name}")
    
    # Attach policies
    print("\n2️⃣  Attaching policies...")
    
    # Basic Lambda execution policy
    try:
        iam.attach_role_policy(
            RoleName=role_name,
            PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'
        )
        print("✅ Attached AWSLambdaBasicExecutionRole")
    except Exception as e:
        print(f"ℹ️  Policy already attached or error: {e}")
    
    # DynamoDB access policy
    dynamodb_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "dynamodb:Scan",
                    "dynamodb:Query",
                    "dynamodb:GetItem",
                    "dynamodb:BatchGetItem"
                ],
                "Resource": [
                    f"arn:aws:dynamodb:{aws_region}:{account_id}:table/PostureEvents",
                    f"arn:aws:dynamodb:{aws_region}:{account_id}:table/PostureData"
                ]
            }
        ]
    }
    
    try:
        iam.put_role_policy(
            RoleName=role_name,
            PolicyName='DynamoDBAccessPolicy',
            PolicyDocument=json.dumps(dynamodb_policy)
        )
        print("✅ Attached DynamoDB access policy")
    except Exception as e:
        print(f"⚠️  Error attaching policy: {e}")
    
    # Step 2: Read Lambda deployment package
    print("\n3️⃣  Reading Lambda deployment package...")
    with open('/Users/anhlam/aws-columbia-hackathon/lambda/posture_tools.zip', 'rb') as f:
        zip_content = f.read()
    print(f"✅ Package size: {len(zip_content) / 1024 / 1024:.2f} MB")
    
    # Step 3: Create or update Lambda function
    function_name = 'posture-tools-function'
    
    print(f"\n4️⃣  Deploying Lambda function: {function_name}")
    
    try:
        # Try to create new function
        response = lambda_client.create_function(
            FunctionName=function_name,
            Runtime='python3.11',
            Role=role_arn,
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': zip_content},
            Description='Bedrock Agent Action Groups for Posture Coach',
            Timeout=60,
            MemorySize=512
        )
        function_arn = response['FunctionArn']
        print(f"✅ Created Lambda function!")
        print(f"   ARN: {function_arn}")
        
    except lambda_client.exceptions.ResourceConflictException:
        # Function exists, update it
        print(f"ℹ️  Function exists, updating code...")
        
        response = lambda_client.update_function_code(
            FunctionName=function_name,
            ZipFile=zip_content
        )
        
        # Wait for update to complete
        print("⏳ Waiting for update to complete...")
        time.sleep(5)
        
        # Update configuration
        response = lambda_client.update_function_configuration(
            FunctionName=function_name,
            Timeout=60,
            MemorySize=512
        )
        function_arn = response['FunctionArn']
        print(f"✅ Updated Lambda function!")
        print(f"   ARN: {function_arn}")
    
    # Step 4: Add resource-based policy for Bedrock
    print("\n5️⃣  Adding Bedrock invoke permissions...")
    
    try:
        lambda_client.add_permission(
            FunctionName=function_name,
            StatementId='AllowBedrockInvoke',
            Action='lambda:InvokeFunction',
            Principal='bedrock.amazonaws.com',
            SourceArn=f'arn:aws:bedrock:{aws_region}:{account_id}:agent/*'
        )
        print("✅ Added Bedrock invoke permission")
    except lambda_client.exceptions.ResourceConflictException:
        print("ℹ️  Permission already exists")
    
    print("\n" + "="*80)
    print("✅ LAMBDA DEPLOYMENT COMPLETE!")
    print("="*80)
    print(f"Function Name: {function_name}")
    print(f"Function ARN:  {function_arn}")
    print(f"Region:        {aws_region}")
    print("="*80)
    
    return function_arn


if __name__ == "__main__":
    deploy_lambda()

