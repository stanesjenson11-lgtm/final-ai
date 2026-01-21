"""
LLM Model Pool - manages multiple LLM instances
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class ModelInstance:
    """Represents a single LLM instance"""
    name: str
    endpoint: str
    model_type: str  # mistral, codellama, etc.
    max_concurrent_users: int
    current_users: int = 0
    total_requests: int = 0
    is_healthy: bool = True
    last_health_check: Optional[float] = None


class ModelPool:
    """
    Manages a pool of LLM instances
    Handles load balancing and failover
    """
    
    def __init__(self):
        self.instances: Dict[str, ModelInstance] = {}
        self.model_queue: Dict[str, asyncio.Queue] = {}
    
    async def add_instance(
        self,
        name: str,
        endpoint: str,
        model_type: str,
        max_concurrent: int = 5
    ):
        """Add an LLM instance to the pool"""
        
        instance = ModelInstance(
            name=name,
            endpoint=endpoint,
            model_type=model_type,
            max_concurrent_users=max_concurrent
        )
        
        self.instances[name] = instance
        self.model_queue[name] = asyncio.Queue(maxsize=max_concurrent)
        
        logger.info(f"Added model instance: {name} ({model_type}) at {endpoint}")
    
    async def remove_instance(self, name: str):
        """Remove an instance from the pool"""
        if name in self.instances:
            del self.instances[name]
            if name in self.model_queue:
                del self.model_queue[name]
            logger.info(f"Removed model instance: {name}")
    
    async def get_available_instance(self, model_type: Optional[str] = None) -> Optional[ModelInstance]:
        """Get an available instance (with load balancing)"""
        
        # Filter by model type if specified
        candidates = [
            inst for inst in self.instances.values()
            if inst.is_healthy and (model_type is None or inst.model_type == model_type)
        ]
        
        if not candidates:
            logger.warning(f"No available instances for model type: {model_type}")
            return None
        
        # Find instance with lowest current users
        instance = min(candidates, key=lambda x: x.current_users)
        
        if instance.current_users >= instance.max_concurrent_users:
            logger.warning(f"Instance {instance.name} at capacity")
            return None
        
        return instance
    
    async def acquire_instance(self, model_type: Optional[str] = None) -> Optional[ModelInstance]:
        """Acquire an instance for use"""
        instance = await self.get_available_instance(model_type)
        
        if instance:
            instance.current_users += 1
            logger.debug(f"Acquired instance: {instance.name} (users: {instance.current_users})")
        
        return instance
    
    async def release_instance(self, instance_name: str):
        """Release an instance back to the pool"""
        if instance_name in self.instances:
            instance = self.instances[instance_name]
            instance.current_users = max(0, instance.current_users - 1)
            instance.total_requests += 1
            logger.debug(f"Released instance: {instance_name} (users: {instance.current_users})")
    
    def get_pool_status(self) -> Dict[str, Any]:
        """Get status of the model pool"""
        total_capacity = sum(i.max_concurrent_users for i in self.instances.values())
        total_in_use = sum(i.current_users for i in self.instances.values())
        
        return {
            "total_instances": len(self.instances),
            "total_capacity": total_capacity,
            "in_use": total_in_use,
            "available": total_capacity - total_in_use,
            "instances": [
                {
                    "name": i.name,
                    "type": i.model_type,
                    "users": i.current_users,
                    "capacity": i.max_concurrent_users,
                    "healthy": i.is_healthy,
                    "requests": i.total_requests,
                }
                for i in self.instances.values()
            ],
        }
    
    async def health_check_all(self, health_check_func):
        """Run health checks on all instances"""
        tasks = []
        for instance in self.instances.values():
            tasks.append(self._health_check_instance(instance, health_check_func))
        
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _health_check_instance(self, instance: ModelInstance, health_check_func):
        """Health check a single instance"""
        try:
            is_healthy = await health_check_func(instance.endpoint)
            instance.is_healthy = is_healthy
            if not is_healthy:
                logger.warning(f"Instance {instance.name} health check failed")
        except Exception as e:
            logger.error(f"Health check error for {instance.name}: {e}")
            instance.is_healthy = False
