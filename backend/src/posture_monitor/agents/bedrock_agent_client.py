"""
AWS Bedrock Agents Client

This client interfaces with AWS Bedrock Agents managed service.
"""

import boto3
import json
import logging
import os
import time
import random
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


@dataclass
class AgentSession:
    """Represents a session with AWS Bedrock Agent"""
    session_id: str
    agent_id: str
    agent_alias_id: str
    created_at: datetime
    
    
@dataclass
class AgentResponse:
    """Response from AWS Bedrock Agent"""
    response_text: str
    session_id: str
    citations: List[Dict[str, Any]]
    trace: Optional[Dict[str, Any]] = None


class BedrockAgentClient:
    """
    Client for AWS Bedrock Agents managed service.
    """
    
    def __init__(self, region_name: str = "us-west-2"):
        self.region_name = region_name
        
        # Get credentials from environment - check different env var names
        access_key = os.getenv("AWS_ACCESS_KEY_ID")
        secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        
        # Load from .env.local if not in environment
        if not access_key or not secret_key:
            from dotenv import load_dotenv
            load_dotenv('.env.local')
            access_key = os.getenv("AWS_ACCESS_KEY_ID")
            secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        
        logger.info(f"AWS credentials check - Access Key: {'***' + access_key[-4:] if access_key else 'NOT_FOUND'}")
        
        if access_key and secret_key:
            logger.info("Using provided AWS credentials")
            self.bedrock_agent_runtime = boto3.client(
                'bedrock-agent-runtime',
                region_name=region_name,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )
            self.bedrock_agent = boto3.client(
                'bedrock-agent',
                region_name=region_name,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )
        else:
            logger.warning("Falling back to default AWS credentials")
            self.bedrock_agent_runtime = boto3.client(
                'bedrock-agent-runtime',
                region_name=region_name
            )
            self.bedrock_agent = boto3.client(
                'bedrock-agent',
                region_name=region_name
            )
        
    def invoke_agent(
        self,
        agent_id: str,
        agent_alias_id: str,
        session_id: str,
        input_text: str,
        enable_trace: bool = False,
        max_retries: int = 3
    ) -> AgentResponse:
        """
        Invoke AWS Bedrock Agent with retry logic.
        """
        last_exception = None
        
        for attempt in range(max_retries + 1):
            try:
                response = self.bedrock_agent_runtime.invoke_agent(
                    agentId=agent_id,
                    agentAliasId=agent_alias_id,
                    sessionId=session_id,
                    inputText=input_text,
                    enableTrace=enable_trace
                )
                
                # Process the streaming response
                response_text = ""
                citations = []
                trace_data = None
                
                for event in response['completion']:
                    if 'chunk' in event:
                        chunk = event['chunk']
                        if 'bytes' in chunk:
                            response_text += chunk['bytes'].decode('utf-8')
                        if 'attribution' in chunk:
                            citations.extend(chunk['attribution'].get('citations', []))
                            
                    if 'trace' in event and enable_trace:
                        trace_data = event['trace']
                        
                return AgentResponse(
                    response_text=response_text,
                    session_id=session_id,
                    citations=citations,
                    trace=trace_data
                )
                
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                last_exception = e
                
                # Handle throttling with exponential backoff
                if error_code == 'ThrottlingException' and attempt < max_retries:
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    logger.warning(f"Bedrock throttling detected. Retrying in {wait_time:.1f}s (attempt {attempt + 1}/{max_retries + 1})")
                    time.sleep(wait_time)
                    continue
                else:
                    logger.error(f"Error invoking Bedrock Agent: {str(e)}")
                    raise
                    
            except Exception as e:
                logger.error(f"Error invoking Bedrock Agent: {str(e)}")
                raise
        
        # If we get here, all retries failed
        logger.error(f"All {max_retries + 1} attempts failed. Last error: {str(last_exception)}")
        raise last_exception
            
    def create_session(self, agent_id: str, agent_alias_id: str) -> AgentSession:
        """Create a new session with the Bedrock Agent"""
        import uuid
        session_id = str(uuid.uuid4())
        
        return AgentSession(
            session_id=session_id,
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            created_at=datetime.utcnow()
        )
        
    def get_agent_info(self, agent_id: str) -> Dict[str, Any]:
        """Get information about a Bedrock Agent"""
        try:
            response = self.bedrock_agent.get_agent(agentId=agent_id)
            return response['agent']
        except Exception as e:
            logger.error(f"Error getting agent info: {str(e)}")
            raise

