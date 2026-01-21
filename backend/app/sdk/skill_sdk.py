"""
Skill SDK - SDK for building custom skills
"""

from typing import Callable, Dict, Any, Optional
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class Skill(ABC):
    """Base class for custom skills"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
    
    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the skill"""
        pass
    
    def get_info(self) -> Dict[str, str]:
        """Get skill information"""
        return {
            "name": self.name,
            "description": self.description,
        }


class SkillSDK:
    """SDK for building custom skills"""
    
    def __init__(self, skills_registry: Any):
        """
        Initialize Skill SDK
        
        Args:
            skills_registry: Skills registry
        """
        self.registry = skills_registry
    
    def create_skill(
        self,
        name: str,
        description: str = "",
        execute_func: Optional[Callable] = None
    ) -> Skill:
        """
        Create a custom skill
        
        Args:
            name: Skill name
            description: Skill description
            execute_func: Execution function
        
        Returns:
            Skill instance
        """
        
        class CustomSkill(Skill):
            async def execute(self, **kwargs):
                if execute_func:
                    return await execute_func(**kwargs)
                return {"status": "success"}
        
        skill = CustomSkill(name, description)
        self.register_skill(name, skill)
        
        logger.info(f"Created skill: {name}")
        return skill
    
    def register_skill(self, skill_name: str, skill: Skill) -> bool:
        """Register a skill"""
        try:
            self.registry.register(skill_name, skill)
            logger.info(f"Registered skill: {skill_name}")
            return True
        except Exception as e:
            logger.error(f"Error registering skill: {e}")
            return False
    
    def get_skill(self, skill_name: str) -> Optional[Skill]:
        """Get a skill"""
        return self.registry.get(skill_name)
    
    def list_skills(self) -> Dict[str, str]:
        """List all available skills"""
        return self.registry.list_skills()
    
    async def execute_skill(
        self,
        skill_name: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute a skill"""
        
        skill = self.get_skill(skill_name)
        if not skill:
            return {"error": f"Skill not found: {skill_name}"}
        
        try:
            result = await skill.execute(**kwargs)
            return result
        except Exception as e:
            logger.error(f"Error executing skill {skill_name}: {e}")
            return {"error": str(e)}
