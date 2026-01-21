"""
Fallback LLM - fallback when primary models are unavailable
"""

from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class FallbackLLM:
    """Provides fallback LLM responses when primary is unavailable"""
    
    def __init__(self, use_cloud_api: bool = True):
        """
        Initialize fallback LLM
        
        Args:
            use_cloud_api: Whether to use cloud APIs (OpenAI, Claude) as fallback
        """
        self.use_cloud_api = use_cloud_api
        self.fallback_api_key: Optional[str] = None
        self.fallback_model = "gpt-3.5-turbo"  # Default fallback
    
    def set_api_key(self, api_key: str):
        """Set API key for cloud fallback"""
        self.fallback_api_key = api_key
    
    async def generate_fallback_response(
        self,
        prompt: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate response using fallback mechanism
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters
        
        Returns:
            Response dict
        """
        
        if self.use_cloud_api and self.fallback_api_key:
            return await self._call_cloud_api(prompt, **kwargs)
        else:
            return await self._generate_local_fallback(prompt, **kwargs)
    
    async def _call_cloud_api(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Call cloud API for fallback"""
        try:
            import openai
            
            openai.api_key = self.fallback_api_key
            
            response = await openai.ChatCompletion.acreate(
                model=self.fallback_model,
                messages=[{"role": "user", "content": prompt}],
                **kwargs
            )
            
            return {
                "response": response.choices[0].message.content,
                "model": "openai-fallback",
                "fallback": True,
            }
        
        except Exception as e:
            logger.error(f"Cloud API fallback error: {e}")
            return await self._generate_local_fallback(prompt, **kwargs)
    
    async def _generate_local_fallback(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate a basic response locally when all else fails"""
        
        # Extract key info from prompt
        response = self._simple_response(prompt)
        
        return {
            "response": response,
            "model": "fallback-local",
            "fallback": True,
            "limited": True,
        }
    
    def _simple_response(self, prompt: str) -> str:
        """Generate a simple fallback response"""
        
        # Basic pattern matching for common queries
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ["hello", "hi", "hey"]):
            return "Hello! I'm an AI agent. How can I help you today?"
        
        elif any(word in prompt_lower for word in ["what time", "current time"]):
            from datetime import datetime
            return f"The current time is {datetime.now().isoformat()}"
        
        elif any(word in prompt_lower for word in ["summarize", "summary"]):
            return "I understand you want a summary. Please provide the text to summarize."
        
        else:
            return "I encountered a temporary issue. Could you rephrase your request?"
    
    def set_fallback_model(self, model_name: str):
        """Set fallback model name"""
        self.fallback_model = model_name
        logger.info(f"Fallback model set to: {model_name}")
