"""
Planner Agent - breaks down complex goals into steps
"""

from typing import List, Dict, Any
from .base import Agent, AgentContext, AgentAction
import logging

logger = logging.getLogger(__name__)


class PlannerAgent(Agent):
    """
    Specialized agent for planning
    Breaks down goals into actionable steps
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.plan: List[Dict[str, Any]] = []
    
    async def plan_goal(self, goal: str, context: AgentContext) -> List[Dict[str, Any]]:
        """
        Create a plan to achieve the goal
        
        Args:
            goal: The goal to plan for
            context: Execution context
        
        Returns:
            List of planned steps
        """
        if not self.llm_client:
            raise ValueError("LLM client not configured")
        
        prompt = f"""You are a planning expert. Break down this goal into clear, actionable steps.

Goal: {goal}

Provide 3-7 concrete steps. Format each step as:
Step N: [description]
Reason: [why this step is needed]
Skills needed: [list comma-separated skills]

Plan:"""
        
        response = await self.llm_client.generate(prompt)
        
        # Parse response into structured plan
        self.plan = self._parse_plan(response)
        
        logger.info(f"Created plan with {len(self.plan)} steps")
        return self.plan
    
    def _parse_plan(self, response: str) -> List[Dict[str, Any]]:
        """Parse LLM response into structured plan"""
        steps = []
        
        lines = response.split("\\n")
        current_step = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith("Step"):
                if current_step:
                    steps.append(current_step)
                
                current_step = {
                    "description": line.split(":", 1)[1].strip() if ":" in line else line,
                    "reason": "",
                    "skills": [],
                }
            
            elif line.startswith("Reason:") and current_step:
                current_step["reason"] = line.split(":", 1)[1].strip()
            
            elif line.startswith("Skills needed:") and current_step:
                skills_str = line.split(":", 1)[1].strip()
                current_step["skills"] = [s.strip() for s in skills_str.split(",")]
        
        if current_step:
            steps.append(current_step)
        
        return steps
    
    async def _act(self, action: AgentAction, context: AgentContext) -> str:
        """Planner doesn't directly act - it just plans"""
        return f"Plan created with {len(self.plan)} steps"
    
    def get_plan(self) -> List[Dict[str, Any]]:
        """Get current plan"""
        return self.plan
