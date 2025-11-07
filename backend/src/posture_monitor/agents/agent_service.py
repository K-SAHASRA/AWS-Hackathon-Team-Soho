"""
AWS Bedrock Agent Service

Service for managing interactions with AWS Bedrock Agents.
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass

from .bedrock_agent_client import BedrockAgentClient, AgentSession, AgentResponse

logger = logging.getLogger(__name__)


@dataclass
class AgentConfig:
    """Configuration for an agent"""
    agent_id: str
    agent_alias_id: str
    name: str
    description: str
    instruction: str
    foundation_model: str


class AgentService:
    """
    Service for managing AI agents using AWS Bedrock Agents.
    """
    
    def __init__(self):
        self.bedrock_client = BedrockAgentClient()
        self.agents: Dict[str, AgentConfig] = {}
        self.active_sessions: Dict[str, AgentSession] = {}
        
    def register_agent(self, config: AgentConfig):
        """Register an agent configuration"""
        self.agents[config.name] = config
        logger.info(f"Registered agent: {config.name}")
        
    def create_session(self, agent_name: str) -> AgentSession:
        """Create a new session with an agent"""
        if agent_name not in self.agents:
            raise ValueError(f"Agent {agent_name} not found")
            
        config = self.agents[agent_name]
        session = self.bedrock_client.create_session(
            agent_id=config.agent_id,
            agent_alias_id=config.agent_alias_id
        )
        
        self.active_sessions[session.session_id] = session
        logger.info(f"Created session {session.session_id} for agent {agent_name}")
        
        return session
        
    def chat_with_agent(
        self,
        session_id: str,
        message: str,
        enable_trace: bool = False
    ) -> AgentResponse:
        """
        Send a message to an agent and get response.
        """
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found. Please create a new session first.")
            
        session = self.active_sessions[session_id]
        config = None
        
        # Find config by agent_id
        for agent_config in self.agents.values():
            if agent_config.agent_id == session.agent_id:
                config = agent_config
                break
                    
        if not config:
            raise ValueError(f"Agent configuration not found for session {session_id}")
            
        try:
            logger.info(f"Invoking Bedrock agent: {config.agent_id}")
            
            response = self.bedrock_client.invoke_agent(
                agent_id=config.agent_id,
                agent_alias_id=config.agent_alias_id,
                session_id=session_id,
                input_text=message,
                enable_trace=enable_trace
            )
            
            logger.info(f"Agent response for session {session_id}: {len(response.response_text)} characters")
            return response
            
        except Exception as e:
            logger.error(f"Error in agent chat: {str(e)}")
            raise
            
    def list_active_sessions(self) -> List[AgentSession]:
        """List all active sessions"""
        return list(self.active_sessions.values())
        
    def close_session(self, session_id: str):
        """Close an agent session"""
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]
            logger.info(f"Closed session {session_id}")


# Global agent service instance
agent_service = AgentService()


def register_posture_agent():
    """Register the posture monitoring agent"""
    
    # PostureCoachAgent
    posture_coach_agent = AgentConfig(
        agent_id="XXAP94U8GZ",
        agent_alias_id="TSTALIASID",
        name="PostureCoachAgent",
        description="AI agent specialized in posture monitoring and wellness coaching",
        instruction="""You are the Posture Coach Agent for the posture monitoring system. You help users maintain healthy sitting posture and overall wellness.

Your responsibilities:
1. Monitor and analyze posture data from sensors (acceleration and pressure readings)
2. Provide real-time feedback on posture quality
3. Suggest adjustments to improve sitting position
4. Remind users to take breaks and move around
5. Explain posture patterns in simple, conversational language
6. Engage users and clinicians with actionable, personalized health insights

Data you'll receive includes:
- Acceleration (x, y, z) from IMU sensors
- Pressure readings (p1, p2, p3, p4) from chair sensors
- Timestamp information

Always maintain a supportive, encouraging tone while being informative about proper posture and health.""",
        foundation_model="arn:aws:bedrock:us-west-2:283141160747:inference-profile/us.anthropic.claude-3-7-sonnet-20250219-v1:0"
    )
    agent_service.register_agent(posture_coach_agent)

