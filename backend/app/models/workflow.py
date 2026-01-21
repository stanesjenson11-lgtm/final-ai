"""
Workflow model - Agent orchestration
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, JSON, Text, Index, Integer, Float, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid
from enum import Enum

from ..core.database import Base


class WorkflowStatus(str, Enum):
    """Workflow status"""
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
    PAUSED = "paused"


class Workflow(Base):
    """
    Workflow model - orchestrates multiple agents
    Workflows can run agents sequentially or in parallel
    """
    __tablename__ = "workflows"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Basic info
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Workflow definition (DAG-like structure)
    # Example: {
    #   "nodes": [
    #     {"id": "agent1", "agent_id": "...", "type": "agent"},
    #     {"id": "agent2", "agent_id": "...", "type": "agent"},
    #     {"id": "condition1", "type": "condition", "condition": "..."}
    #   ],
    #   "edges": [
    #     {"from": "agent1", "to": "agent2"},
    #     {"from": "agent2", "to": "condition1"}
    #   ]
    # }
    definition = Column(JSON, nullable=False)
    
    # Execution settings
    parallel_execution = Column(Boolean, default=False, nullable=False)
    timeout_seconds = Column(Integer, default=600, nullable=False)
    retry_on_failure = Column(Boolean, default=True, nullable=False)
    max_retries = Column(Integer, default=3, nullable=False)
    
    # Trigger configuration
    trigger_type = Column(String(50), default="manual", nullable=False)  # manual, scheduled, webhook, event
    trigger_config = Column(JSON, nullable=True)  # Cron expression, webhook URL, etc.
    
    # Status and tracking
    status = Column(SQLEnum(WorkflowStatus), default=WorkflowStatus.DRAFT, nullable=False, index=True)
    execution_count = Column(Integer, default=0, nullable=False)
    last_execution_status = Column(String(50), nullable=True)  # success, failed, running
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_executed_at = Column(DateTime, nullable=True)
    
    # Created by
    created_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Indexes
    __table_args__ = (
        Index("idx_workflow_tenant", "tenant_id"),
        Index("idx_workflow_tenant_status", "tenant_id", "status"),
    )
    
    def __repr__(self):
        return f"<Workflow {self.name} ({self.id})>"


from sqlalchemy import Integer
