"""
Base Agent class - foundation for all AI agents
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import logging
from enum import Enum

logger = logging.getLogger(__name__)


@dataclass
class AgentContext:
    """Context for agent execution"""
    user_id: str
    tenant_id: str
    agent_id: str
    execution_id: str
    goal: str
    input_text: str
    memory: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentAction:
    """Represents an action the agent wants to take"""
    skill: str  # Name of the skill to use
    input: Dict[str, Any]  # Input parameters for the skill
    reasoning: str = ""  # Why the agent chose this action


@dataclass
class AgentThought:
    """Represents agent's reasoning"""
    thought: str
    action: Optional[AgentAction] = None
    observation: Optional[str] = None


class AgentState(str, Enum):
    """Agent execution state"""
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    OBSERVING = "observing"
    COMPLETE = "complete"
    ERROR = "error"


class Agent(ABC):
    """
    Base Agent class - all AI agents inherit from this
    Implements the ReAct (Reasoning + Acting) pattern
    """
    
    def __init__(
        self,
        agent_id: str,
        name: str,
        skills: List[str],
        memory_manager: Any = None,
        llm_client: Any = None,
        max_iterations: int = 10,
        timeout_seconds: int = 300,
    ):
        """
        Initialize agent
        
        Args:
            agent_id: Unique agent ID
            name: Human-readable name
            skills: List of available skills
            memory_manager: Memory management system
            llm_client: LLM client for reasoning
            max_iterations: Max reasoning iterations
            timeout_seconds: Execution timeout
        """
        self.agent_id = agent_id
        self.name = name
        self.skills = {skill: None for skill in skills}  # Skill registry
        self.memory_manager = memory_manager
        self.llm_client = llm_client
        self.max_iterations = max_iterations
        self.timeout_seconds = timeout_seconds
        
        self.state = AgentState.IDLE
        self.iterations = 0
        self.thought_history: List[AgentThought] = []
        
        logger.info(f"Agent initialized: {self.name} ({self.agent_id})")
    
    async def act(self, context: AgentContext) -> Tuple[str, Dict[str, Any]]:
        """
        Main agent execution method
        Implements: Observe -> Think -> Act -> Repeat
        
        Args:
            context: Execution context
        
        Returns:
            Tuple of (final_output, metadata)
        """
        self.state = AgentState.THINKING
        self.iterations = 0
        self.thought_history = []
        
        try:
            # Get initial observations
            observations = await self._observe(context)
            
            while self.iterations < self.max_iterations:
                self.iterations += 1
                logger.debug(f"Agent {self.name} iteration {self.iterations}")
                
                # Think: Generate reasoning and action plan
                thought = await self._think(context, observations)
                self.thought_history.append(thought)
                
                if not thought.action:
                    # Agent decided to stop
                    logger.info(f"Agent {self.name} decided to stop")
                    break
                
                # Act: Execute the chosen action
                self.state = AgentState.ACTING
                observation = await self._act(thought.action, context)
                thought.observation = observation
                observations += f"\\n{observation}"
                
                # Check if we reached a goal
                if await self._is_goal_reached(context, observations):
                    logger.info(f"Agent {self.name} reached goal")
                    break
            
            # Generate final response
            final_output = await self._generate_response(context, observations)
            
            self.state = AgentState.COMPLETE
            return final_output, {
                "iterations": self.iterations,
                "thoughts": len(self.thought_history),
                "status": "success",
            }
            
        except Exception as e:
            logger.error(f"Agent {self.name} error: {e}", exc_info=True)
            self.state = AgentState.ERROR
            return "", {
                "iterations": self.iterations,
                "status": "error",
                "error": str(e),
            }
    
    async def _observe(self, context: AgentContext) -> str:
        """Observe the current state and context"""
        observations = f"Goal: {context.goal}\\nInput: {context.input_text}"
        
        # Add memory if available
        if self.memory_manager:
            relevant_memory = await self.memory_manager.retrieve(
                context.input_text,
                tenant_id=context.tenant_id
            )
            if relevant_memory:
                observations += f"\\nRelevant Memory: {relevant_memory}"
        
        return observations
    
    async def _think(self, context: AgentContext, observations: str) -> AgentThought:
        """Use LLM to reason and plan next action"""
        if not self.llm_client:
            raise ValueError("LLM client not configured")
        
        # Create thinking prompt
        prompt = self._create_thinking_prompt(context, observations)
        
        # Get LLM response
        response = await self.llm_client.generate(prompt)
        
        # Parse response to extract thought and action
        thought = self._parse_response(response)
        
        return thought
    
    @abstractmethod
    async def _act(self, action: AgentAction, context: AgentContext) -> str:
        """Execute the chosen action (override in subclasses)"""
        pass
    
    async def _is_goal_reached(self, context: AgentContext, observations: str) -> bool:
        """Check if agent reached its goal"""
        if not self.llm_client:
            return False
        
        prompt = f"""Given the goal and observations, has the goal been reached?
Goal: {context.goal}
Observations: {observations}

Answer with 'YES' or 'NO'."""
        
        response = await self.llm_client.generate(prompt)
        return "YES" in response.upper()
    
    async def _generate_response(self, context: AgentContext, observations: str) -> str:
        """Generate final response based on reasoning"""
        if not self.llm_client:
            return "Agent execution completed"
        
        prompt = f"""Based on the goal and your work, provide a concise final answer.
Goal: {context.goal}
Your work: {observations}

Final answer:"""
        
        response = await self.llm_client.generate(prompt)
        return response
    
    def _create_thinking_prompt(self, context: AgentContext, observations: str) -> str:
        """Create prompt for LLM thinking"""
        skills_description = ", ".join(self.skills.keys())
        
        return f"""You are an AI agent. Reason step by step.

Available skills: {skills_description}
Goal: {context.goal}
Observations: {observations}

Think carefully. Should you:
1. Use a skill? (format: Skill: [skill_name], Input: [...])
2. Stop and provide final answer?

Your reasoning:"""
    
    def _parse_response(self, response: str) -> AgentThought:
        """Parse LLM response to extract thought and action"""
        thought_obj = AgentThought(thought=response)
        
        # Try to extract action from response
        if "Skill:" in response:
            lines = response.split("\\n")
            for i, line in enumerate(lines):
                if "Skill:" in line:
                    skill = line.split("Skill:")[1].strip().split(",")[0].strip()
                    if skill in self.skills:
                        # Found a valid skill
                        thought_obj.action = AgentAction(
                            skill=skill,
                            input={},
                            reasoning=response
                        )
        
        return thought_obj
    
    def register_skill(self, skill_name: str, skill_func: Any):
        """Register a skill that the agent can use"""
        self.skills[skill_name] = skill_func
        logger.debug(f"Registered skill: {skill_name}")
    
    def get_state(self) -> Dict[str, Any]:
        """Get current agent state"""
        return {
            "name": self.name,
            "state": self.state.value,
            "iterations": self.iterations,
            "thoughts": len(self.thought_history),
        }
