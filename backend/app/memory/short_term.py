"""
Short-term Memory - Redis-backed session memory
"""

from typing import Dict, Any, Optional, List
import redis.asyncio as redis
from datetime import timedelta
import json
import logging

logger = logging.getLogger(__name__)


class ShortTermMemory:
    """Redis-backed short-term memory for agent sessions"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """
        Initialize short-term memory
        
        Args:
            redis_url: Redis connection URL
        """
        self.redis_url = redis_url
        self.client: Optional[redis.Redis] = None
        self.default_ttl = 3600  # 1 hour
    
    async def connect(self):
        """Connect to Redis"""
        self.client = await redis.from_url(self.redis_url)
        logger.info("Connected to Redis for short-term memory")
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.client:
            await self.client.close()
    
    async def store(
        self,
        key: str,
        value: Any,
        tenant_id: str,
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """
        Store value in short-term memory
        
        Args:
            key: Memory key
            value: Value to store
            tenant_id: Tenant ID for scoping
            ttl_seconds: Time to live in seconds
        
        Returns:
            True if successful
        """
        if not self.client:
            await self.connect()
        
        ttl = ttl_seconds or self.default_ttl
        full_key = f"memory:{tenant_id}:{key}"
        
        try:
            value_json = json.dumps(value) if not isinstance(value, str) else value
            await self.client.setex(full_key, ttl, value_json)
            logger.debug(f"Stored memory: {full_key} (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.error(f"Error storing memory: {e}")
            return False
    
    async def retrieve(self, key: str, tenant_id: str) -> Optional[Any]:
        """Retrieve value from short-term memory"""
        if not self.client:
            await self.connect()
        
        full_key = f"memory:{tenant_id}:{key}"
        
        try:
            value = await self.client.get(full_key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error retrieving memory: {e}")
            return None
    
    async def delete(self, key: str, tenant_id: str) -> bool:
        """Delete from short-term memory"""
        if not self.client:
            await self.connect()
        
        full_key = f"memory:{tenant_id}:{key}"
        
        try:
            await self.client.delete(full_key)
            return True
        except Exception as e:
            logger.error(f"Error deleting memory: {e}")
            return False
    
    async def list_keys(self, tenant_id: str, pattern: str = "*") -> List[str]:
        """List memory keys for a tenant"""
        if not self.client:
            await self.connect()
        
        full_pattern = f"memory:{tenant_id}:{pattern}"
        
        try:
            keys = await self.client.keys(full_pattern)
            return [k.decode() if isinstance(k, bytes) else k for k in keys]
        except Exception as e:
            logger.error(f"Error listing keys: {e}")
            return []
    
    async def clear_tenant_memory(self, tenant_id: str) -> int:
        """Clear all memory for a tenant"""
        if not self.client:
            await self.connect()
        
        pattern = f"memory:{tenant_id}:*"
        
        try:
            keys = await self.client.keys(pattern)
            if keys:
                deleted = await self.client.delete(*keys)
                logger.info(f"Cleared {deleted} memory entries for tenant {tenant_id}")
                return deleted
            return 0
        except Exception as e:
            logger.error(f"Error clearing memory: {e}")
            return 0
