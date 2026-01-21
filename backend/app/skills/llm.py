"""
LLM Skill - allows agents to use language models
"""

from typing import Dict, Any, Optional
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class LLMSkill:
    """Skill for agents to use LLM capabilities"""
    
    def __init__(self, llm_client: Any, model_name: str = "mistral-7b"):
        """
        Initialize LLM skill
        
        Args:
            llm_client: LLM client instance
            model_name: Model to use
        """
        self.llm_client = llm_client
        self.model_name = model_name
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate text using LLM
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            Generated text
        """
        if not self.llm_client:
            raise ValueError("LLM client not configured")
        
        try:
            response = await self.llm_client.generate(
                prompt=prompt,
                model=self.model_name,
                **kwargs
            )
            return response
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            raise
    
    async def generate_with_context(
        self,
        prompt: str,
        context: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Generate with additional context
        
        Args:
            prompt: Input prompt
            context: Additional context
            **kwargs: Additional parameters
        
        Returns:
            Generated text
        """
        full_prompt = prompt
        if context:
            full_prompt = f"Context: {context}\\n\\nPrompt: {prompt}"
        
        return await self.generate(full_prompt, **kwargs)
    
    async def summarize(self, text: str, max_length: int = 200) -> str:
        """Summarize text"""
        prompt = f"""Summarize the following text in {max_length} words or less:

{text}

Summary:"""
        return await self.generate(prompt)
    
    async def extract_keywords(self, text: str) -> list:
        """Extract keywords from text"""
        prompt = f"""Extract the 5-10 most important keywords from this text.
Return as comma-separated list.

Text: {text}

Keywords:"""
        response = await self.generate(prompt)
        return [kw.strip() for kw in response.split(",")]
    
    async def classify(self, text: str, categories: list) -> str:
        """Classify text into one of the given categories"""
        categories_str = ", ".join(categories)
        prompt = f"""Classify the following text into one of these categories: {categories_str}
Return only the category name.

Text: {text}

Category:"""
        return await self.generate(prompt)
