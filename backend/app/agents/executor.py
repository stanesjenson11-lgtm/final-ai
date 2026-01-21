"""
Executor Agent - executes skills and handles errors
"""

from typing import Any, Dict, List
from .base import Agent, AgentContext, AgentAction
import logging

logger = logging.getLogger(__name__)


class ExecutorAgent(Agent):
    """
    Specialized agent for executing skills
    Handles errors, retries, and monitoring
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.execution_history: List[Dict[str, Any]] = []
    
    async def _act(self, action: AgentAction, context: AgentContext) -> str:
        """Execute the chosen skill with error handling"""
        
        if action.skill not in self.skills:
            error_msg = f"Unknown skill: {action.skill}"
            logger.error(error_msg)
            return f"Error: {error_msg}"
        
        skill_func = self.skills[action.skill]
        
        if not skill_func:
            error_msg = f"Skill not registered: {action.skill}"
            logger.error(error_msg)
            return f"Error: {error_msg}"
        
        try:
            # Record execution
            execution_record = {
                "skill": action.skill,
                "input": action.input,
                "status": "executing",
            }
            
            # Execute skill
            result = await skill_func(**action.input) if callable(skill_func) else "Skill executed"
            
            execution_record["status"] = "success"
            execution_record["output"] = result
            
            self.execution_history.append(execution_record)
            
            logger.info(f"Skill {action.skill} executed successfully")
            return result
            
        except Exception as e:
            error_msg = f"Skill execution error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            execution_record["status"] = "failed"
            execution_record["error"] = str(e)
            self.execution_history.append(execution_record)
            
            return f"Error executing {action.skill}: {str(e)}"
    
    async def execute_with_retry(
        self,
        action: AgentAction,
        context: AgentContext,
        max_retries: int = 3
    ) -> str:
        """Execute skill with automatic retry on failure"""
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Executing {action.skill} (attempt {attempt + 1}/{max_retries})")
                result = await self._act(action, context)
                
                if "Error" not in result:
                    return result
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt == max_retries - 1:
                    return f"Failed after {max_retries} attempts: {str(e)}"
        
        return "Execution failed after retries"
    
    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get history of executed skills"""
        return self.execution_history
