"""
Agent SDK - SDK for building custom agents
"""

from typing import List, Dict, Any, Callable, Optional
from ..agents.base import Agent, AgentContext
import logging

logger = logging.getLogger(__name__)


class AgentSDK:
    """SDK for building custom agents"""
    
    def __init__(self, registry: Any, skills_registry: Any):
        """
        Initialize Agent SDK
        
        Args:
            registry: Agent registry
            skills_registry: Skills registry
        """
        self.registry = registry
        self.skills_registry = skills_registry
    
    def create_agent(
        self,
        agent_id: str,
        name: str,
        skills: List[str],
        system_prompt: str,
        max_iterations: int = 10,
        timeout_seconds: int = 300
    ) -> Agent:
        """
        Create a new custom agent
        
        Args:
            agent_id: Unique agent ID
            name: Agent name
            skills: List of skills to include
            system_prompt: System prompt for the agent
            max_iterations: Max reasoning iterations
            timeout_seconds: Execution timeout
        
        Returns:
            Created agent
        """
        
        agent = Agent(
            agent_id=agent_id,
            name=name,
            skills=skills,
            max_iterations=max_iterations,
            timeout_seconds=timeout_seconds,
        )
        
        # Register skills
        for skill_name in skills:
            skill = self.skills_registry.get(skill_name)
            if skill:
                agent.register_skill(skill_name, skill)
            else:
                logger.warning(f"Skill not found: {skill_name}")
        
        # Register agent
        self.registry.register_agent(agent_id, agent)
        
        logger.info(f"Created agent: {name} ({agent_id})")
        return agent
    
    def add_skill(self, agent_id: str, skill_name: str) -> bool:
        """Add a skill to an agent"""
        
        agent = self.registry.get_agent(agent_id)
        if not agent:
            logger.error(f"Agent not found: {agent_id}")
            return False
        
        skill = self.skills_registry.get(skill_name)
        if not skill:
            logger.error(f"Skill not found: {skill_name}")
            return False
        
        agent.register_skill(skill_name, skill)
        logger.info(f"Added skill {skill_name} to agent {agent_id}")
        return True
    
    def remove_agent(self, agent_id: str) -> bool:
        """Remove an agent"""
        self.registry.unregister_agent(agent_id)
        logger.info(f"Removed agent: {agent_id}")
        return True
    
    async def execute_agent(
        self,
        agent_id: str,
        goal: str,
        input_text: str,
        user_id: str,
        tenant_id: str,
        execution_id: str
    ) -> Dict[str, Any]:
        """
        Execute an agent
        
        Args:
            agent_id: Agent ID
            goal: Agent goal
            input_text: Input text
            user_id: User ID
            tenant_id: Tenant ID
            execution_id: Execution ID
        
        Returns:
            Execution result
        """
        
        agent = self.registry.get_agent(agent_id)
        if not agent:
            return {"error": f"Agent not found: {agent_id}"}
        
        context = AgentContext(
            user_id=user_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            execution_id=execution_id,
            goal=goal,
            input_text=input_text,
        )
        
        result, metadata = await agent.act(context)
        
        return {
            "output": result,
            "agent_id": agent_id,
            "execution_id": execution_id,
            **metadata,
        }
