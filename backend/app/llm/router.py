"""
LLM Router - routes requests to best available model
"""

from typing import Optional, Dict, Any
from .model_pool import ModelPool
import logging

logger = logging.getLogger(__name__)


class LLMRouter:
    """Routes LLM requests to available models with fallback"""
    
    def __init__(self, model_pool: ModelPool):
        """
        Initialize router
        
        Args:
            model_pool: ModelPool instance
        """
        self.model_pool = model_pool
        self.routing_policy = "load_balance"  # or "fastest", "cheapest"
    
    async def route_prompt(
        self,
        prompt: str,
        preferred_model: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Route prompt to best available model
        
        Args:
            prompt: Input prompt
            preferred_model: Preferred model type
            **kwargs: Additional parameters
        
        Returns:
            Response from model
        """
        
        # Get available instance
        instance = await self.model_pool.acquire_instance(model_type=preferred_model)
        
        if not instance:
            logger.error(f"No available instances for model: {preferred_model}")
            raise RuntimeError("No available LLM instances")
        
        try:
            logger.debug(f"Routing to {instance.name}")
            
            # Call the LLM endpoint
            response = await self._call_llm(instance.endpoint, prompt, **kwargs)
            
            return {
                "response": response,
                "model": instance.name,
                "type": instance.model_type,
            }
            
        except Exception as e:
            logger.error(f"Error calling LLM {instance.name}: {e}")
            raise
            
        finally:
            # Always release the instance
            await self.model_pool.release_instance(instance.name)
    
    async def _call_llm(self, endpoint: str, prompt: str, **kwargs) -> str:
        """Call LLM endpoint"""
        # This would call the actual LLM endpoint
        # For now, placeholder
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{endpoint}/generate",
                json={
                    "prompt": prompt,
                    **kwargs
                }
            )
            return response.json().get("response", "")
    
    def set_routing_policy(self, policy: str):
        """Set routing policy"""
        valid_policies = ["load_balance", "fastest", "cheapest"]
        if policy not in valid_policies:
            raise ValueError(f"Invalid policy: {policy}")
        self.routing_policy = policy
        logger.info(f"Routing policy set to: {policy}")
    
    async def get_router_stats(self) -> Dict[str, Any]:
        """Get router statistics"""
        return {
            "policy": self.routing_policy,
            "pool": self.model_pool.get_pool_status(),
        }
