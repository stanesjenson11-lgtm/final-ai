"""
Memory Skill - access and manipulate agent memory
"""

from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class MemorySkill:
    """Skill for agents to access and manage memory"""
    
    def __init__(self, memory_manager: Any):
        """
        Initialize memory skill
        
        Args:
            memory_manager: Memory manager instance
        """
        self.memory_manager = memory_manager
    
    async def store(
        self,
        key: str,
        value: Any,
        tenant_id: str,
        ttl_seconds: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Store information in short-term memory
        
        Args:
            key: Memory key
            value: Value to store
            tenant_id: Tenant ID for multi-tenancy
            ttl_seconds: Time to live in seconds
        
        Returns:
            Status dict
        """
        try:
            await self.memory_manager.store_short_term(
                key=key,
                value=value,
                tenant_id=tenant_id,
                ttl_seconds=ttl_seconds
            )
            return {"status": "success", "key": key}
        except Exception as e:
            logger.error(f"Memory store error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def retrieve(
        self,
        query: str,
        tenant_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve information from memory
        
        Args:
            query: Search query
            tenant_id: Tenant ID
            limit: Max results
        
        Returns:
            List of matching memories
        """
        try:
            results = await self.memory_manager.retrieve(
                query=query,
                tenant_id=tenant_id,
                limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Memory retrieve error: {e}")
            return []
    
    async def recall(
        self,
        key: str,
        tenant_id: str
    ) -> Optional[Any]:
        """Recall a specific memory by key"""
        try:
            return await self.memory_manager.recall_short_term(
                key=key,
                tenant_id=tenant_id
            )
        except Exception as e:
            logger.error(f"Memory recall error: {e}")
            return None
    
    async def forget(
        self,
        key: str,
        tenant_id: str
    ) -> Dict[str, Any]:
        """Delete a memory"""
        try:
            await self.memory_manager.delete_short_term(
                key=key,
                tenant_id=tenant_id
            )
            return {"status": "success", "deleted": key}
        except Exception as e:
            logger.error(f"Memory forget error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def store_long_term(
        self,
        text: str,
        tenant_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Store information in long-term (vector) memory
        
        Args:
            text: Text to store
            tenant_id: Tenant ID
            metadata: Additional metadata
        
        Returns:
            Status dict with ID
        """
        try:
            memory_id = await self.memory_manager.store_long_term(
                text=text,
                tenant_id=tenant_id,
                metadata=metadata
            )
            return {"status": "success", "memory_id": memory_id}
        except Exception as e:
            logger.error(f"Long-term memory store error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def search_long_term(
        self,
        query: str,
        tenant_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Search long-term memory using semantic similarity"""
        try:
            results = await self.memory_manager.search_long_term(
                query=query,
                tenant_id=tenant_id,
                limit=limit
            )
            return results
        except Exception as e:
            logger.error(f"Long-term memory search error: {e}")
            return []
