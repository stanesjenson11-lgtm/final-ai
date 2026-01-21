"""
Execution model - Track agent and workflow executions
"""

from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Text, Index, Enum as SQLEnum, Float, Integer
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid
from enum import Enum

from ..core.database import Base


class ExecutionStatus(str, Enum):
    """Execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class Execution(Base):
    """
    Execution model - tracks every agent/workflow execution
    Used for analytics, billing, audit, and debugging
    """
    __tablename__ = "executions"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # What was executed
    execution_type = Column(String(50), nullable=False)  # agent, workflow
    agent_id = Column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=True)
    workflow_id = Column(PG_UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=True)
    
    # Input and output
    input_text = Column(Text, nullable=False)
    output_text = Column(Text, nullable=True)
    metadata = Column(JSON, default=dict, nullable=False)  # Additional context
    
    # Execution tracking
    status = Column(SQLEnum(ExecutionStatus), default=ExecutionStatus.PENDING, nullable=False, index=True)
    error_message = Column(Text, nullable=True)
    
    # Resource usage (for billing)
    tokens_used = Column(Integer, default=0, nullable=False)
    gpu_seconds = Column(Float, default=0.0, nullable=False)
    execution_time_ms = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # User who triggered it
    triggered_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Parent execution (for nested workflows)
    parent_execution_id = Column(PG_UUID(as_uuid=True), ForeignKey("executions.id"), nullable=True)
    
    # Indexes for queries
    __table_args__ = (
        Index("idx_execution_tenant", "tenant_id"),
        Index("idx_execution_agent", "agent_id"),
        Index("idx_execution_workflow", "workflow_id"),
        Index("idx_execution_status", "status"),
        Index("idx_execution_started", "started_at"),
    )
    
    def __repr__(self):
        return f"<Execution {self.id} - {self.status}>"


from sqlalchemy import Integer
