"""
Skills Registry - manages all available skills
"""

from typing import Dict, Any, Callable
import logging

logger = logging.getLogger(__name__)


class SkillsRegistry:
    """Central registry for all available skills"""
    
    def __init__(self):
        self.skills: Dict[str, Any] = {}
    
    def register(self, skill_name: str, skill_instance: Any):
        """Register a skill"""
        self.skills[skill_name] = skill_instance
        logger.info(f"Skill registered: {skill_name}")
    
    def get(self, skill_name: str) -> Any:
        """Get a skill by name"""
        return self.skills.get(skill_name)
    
    def unregister(self, skill_name: str):
        """Unregister a skill"""
        if skill_name in self.skills:
            del self.skills[skill_name]
            logger.info(f"Skill unregistered: {skill_name}")
    
    def list_skills(self) -> Dict[str, str]:
        """List all available skills"""
        return {name: str(type(skill).__name__) for name, skill in self.skills.items()}
    
    def get_skill_info(self, skill_name: str) -> Dict[str, Any]:
        """Get information about a skill"""
        skill = self.get(skill_name)
        if not skill:
            return {}
        
        return {
            "name": skill_name,
            "type": type(skill).__name__,
            "methods": [m for m in dir(skill) if not m.startswith("_")],
        }


# Global skills registry
_skills_registry: SkillsRegistry = SkillsRegistry()


def get_skills_registry() -> SkillsRegistry:
    """Get the global skills registry"""
    return _skills_registry
