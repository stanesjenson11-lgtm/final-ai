"""
Agent Registry - manages all agents in the system
"""

from typing import Dict, Optional, Type
from .base import Agent
from .planner import PlannerAgent
from .executor import ExecutorAgent
import logging

logger = logging.getLogger(__name__)


class AgentRegistry:
    """
    Central registry for all agents
    Handles agent lifecycle and discovery
    """
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.agent_types: Dict[str, Type[Agent]] = {
            "planner": PlannerAgent,
            "executor": ExecutorAgent,
            "base": Agent,
        }
    
    def register_agent(self, agent_id: str, agent: Agent):
        """Register a new agent"""
        self.agents[agent_id] = agent
        logger.info(f"Agent registered: {agent_id}")
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID"""
        return self.agents.get(agent_id)
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Agent unregistered: {agent_id}")
    
    def list_agents(self) -> Dict[str, Agent]:
        """Get all registered agents"""
        return self.agents.copy()
    
    def create_agent(
        self,
        agent_id: str,
        agent_type: str,
        name: str,
        skills: list,
        **kwargs
    ) -> Agent:
        """Factory method to create new agent"""
        
        if agent_type not in self.agent_types:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        agent_class = self.agent_types[agent_type]
        
        agent = agent_class(
            agent_id=agent_id,
            name=name,
            skills=skills,
            **kwargs
        )
        
        self.register_agent(agent_id, agent)
        return agent
    
    def register_agent_type(self, type_name: str, agent_class: Type[Agent]):
        """Register a custom agent type"""
        self.agent_types[type_name] = agent_class
        logger.info(f"Agent type registered: {type_name}")
    
    def get_agent_info(self, agent_id: str) -> Dict:
        """Get information about an agent"""
        agent = self.get_agent(agent_id)
        if not agent:
            return {}
        
        return {
            "id": agent.agent_id,
            "name": agent.name,
            "type": agent.__class__.__name__,
            "skills": list(agent.skills.keys()),
            "state": agent.get_state(),
        }
    
    def get_registry_info(self) -> Dict:
        """Get registry statistics"""
        return {
            "total_agents": len(self.agents),
            "registered_types": list(self.agent_types.keys()),
            "agents": {aid: self.get_agent_info(aid) for aid in self.agents},
        }


# Global registry instance
_registry: Optional[AgentRegistry] = None


def get_registry() -> AgentRegistry:
    """Get or create global agent registry"""
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
    return _registry
