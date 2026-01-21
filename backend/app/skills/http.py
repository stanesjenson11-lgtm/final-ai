"""
HTTP Skill - make HTTP requests from agents
"""

import httpx
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class HTTPSkill:
    """Skill for agents to make HTTP requests"""
    
    def __init__(self, timeout: int = 30, verify_ssl: bool = True):
        """
        Initialize HTTP skill
        
        Args:
            timeout: Request timeout in seconds
            verify_ssl: Whether to verify SSL certificates
        """
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.client = httpx.AsyncClient(timeout=timeout, verify=verify_ssl)
    
    async def get(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Make a GET request
        
        Args:
            url: URL to request
            headers: Request headers
            params: Query parameters
        
        Returns:
            Response dict
        """
        try:
            response = await self.client.get(url, headers=headers, params=params)
            return {
                "status": response.status_code,
                "body": response.text,
                "headers": dict(response.headers),
            }
        except Exception as e:
            logger.error(f"HTTP GET error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def post(
        self,
        url: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Make a POST request"""
        try:
            response = await self.client.post(
                url,
                data=data,
                json=json,
                headers=headers
            )
            return {
                "status": response.status_code,
                "body": response.text,
                "headers": dict(response.headers),
            }
        except Exception as e:
            logger.error(f"HTTP POST error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def put(
        self,
        url: str,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Make a PUT request"""
        try:
            response = await self.client.put(url, json=json, headers=headers)
            return {
                "status": response.status_code,
                "body": response.text,
            }
        except Exception as e:
            logger.error(f"HTTP PUT error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def delete(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Make a DELETE request"""
        try:
            response = await self.client.delete(url, headers=headers)
            return {
                "status": response.status_code,
                "body": response.text,
            }
        except Exception as e:
            logger.error(f"HTTP DELETE error: {e}")
            return {"status": "error", "error": str(e)}
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
    
    def __del__(self):
        """Cleanup"""
        import asyncio
        try:
            asyncio.run(self.close())
        except:
            pass
