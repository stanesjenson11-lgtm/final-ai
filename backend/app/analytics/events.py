"""
Analytics Events - track events for analytics
"""

from typing import Dict, Any, Optional
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """Analytics event types"""
    AGENT_CREATED = "agent_created"
    AGENT_EXECUTED = "agent_executed"
    AGENT_FAILED = "agent_failed"
    WORKFLOW_CREATED = "workflow_created"
    WORKFLOW_EXECUTED = "workflow_executed"
    USER_REGISTERED = "user_registered"
    USER_LOGIN = "user_login"
    PAYMENT_PROCESSED = "payment_processed"


class AnalyticsEvents:
    """Records analytics events"""
    
    def __init__(self, db_session: Any):
        """
        Initialize analytics
        
        Args:
            db_session: Database session
        """
        self.db = db_session
    
    async def log_event(
        self,
        event_type: EventType,
        tenant_id: str,
        user_id: Optional[str] = None,
        resource_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Log an event
        
        Args:
            event_type: Type of event
            tenant_id: Tenant ID
            user_id: User ID (optional)
            resource_id: Associated resource ID (optional)
            metadata: Event metadata
        
        Returns:
            True if successful
        """
        
        try:
            from ..models.audit import AuditLog
            
            log = AuditLog(
                tenant_id=tenant_id,
                user_id=user_id,
                action=event_type.value,
                resource_type=event_type.value.split("_")[0],
                resource_id=resource_id or "",
                metadata=metadata or {},
            )
            
            self.db.add(log)
            await self.db.commit()
            
            logger.debug(f"Logged event: {event_type.value} for tenant {tenant_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error logging event: {e}")
            return False
    
    async def get_usage_stats(
        self,
        tenant_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get usage statistics
        
        Args:
            tenant_id: Tenant ID
            days: Number of days to look back
        
        Returns:
            Usage statistics
        """
        
        try:
            from sqlalchemy import func
            from datetime import timedelta
            from ..models.audit import AuditLog
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Query events
            events = self.db.query(
                AuditLog.action,
                func.count(AuditLog.id).label("count")
            ).filter(
                AuditLog.tenant_id == tenant_id,
                AuditLog.created_at >= cutoff_date
            ).group_by(AuditLog.action).all()
            
            stats = {}
            for action, count in events:
                stats[action] = count
            
            return {
                "tenant_id": tenant_id,
                "period_days": days,
                "events": stats,
            }
        
        except Exception as e:
            logger.error(f"Error getting usage stats: {e}")
            return {}
    
    async def get_top_agents(
        self,
        tenant_id: str,
        limit: int = 10
    ) -> list:
        """Get most used agents"""
        
        try:
            from sqlalchemy import func
            from ..models.audit import AuditLog
            
            results = self.db.query(
                AuditLog.resource_id,
                func.count(AuditLog.id).label("execution_count")
            ).filter(
                AuditLog.tenant_id == tenant_id,
                AuditLog.action == EventType.AGENT_EXECUTED.value
            ).group_by(
                AuditLog.resource_id
            ).order_by(func.count(AuditLog.id).desc()).limit(limit).all()
            
            return [
                {"agent_id": agent_id, "executions": count}
                for agent_id, count in results
            ]
        
        except Exception as e:
            logger.error(f"Error getting top agents: {e}")
            return []
