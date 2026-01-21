"""
Agent model - AI Agent definitions
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, JSON, Text, Index, Float, Integer, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid
from enum import Enum

from ..core.database import Base


class AgentStatus(str, Enum):
    """Agent lifecycle status"""
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
    DISABLED = "disabled"


class Agent(Base):
    """
    Agent model - AI Agent definitions
    Each agent belongs to a tenant and can be assigned multiple skills
    """
    __tablename__ = "agents"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Basic info
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Agent configuration
    system_prompt = Column(Text, nullable=False)
    model = Column(String(255), default="mistral-7b", nullable=False)  # LLM model to use
    temperature = Column(Float, default=0.7, nullable=False)
    max_tokens = Column(Integer, default=2048, nullable=False)
    
    # Skills/Tools assigned to this agent
    skills = Column(JSON, default=list, nullable=False)  # ["email", "http", "memory", ...]
    
    # Behavior configuration
    max_iterations = Column(Integer, default=10, nullable=False)
    timeout_seconds = Column(Integer, default=300, nullable=False)
    
    # Memory settings
    enable_memory = Column(Boolean, default=True, nullable=False)
    memory_retention_days = Column(Integer, default=30, nullable=False)
    
    # Public endpoint for website chatbot
    is_public = Column(Boolean, default=False, nullable=False)
    public_key = Column(String(255), unique=True, nullable=True, index=True)
    
    # Status and tracking
    status = Column(SQLEnum(AgentStatus), default=AgentStatus.DRAFT, nullable=False, index=True)
    execution_count = Column(Integer, default=0, nullable=False)
    total_tokens_used = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_executed_at = Column(DateTime, nullable=True)
    
    # Created by
    created_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Indexes
    __table_args__ = (
        Index("idx_agent_tenant", "tenant_id"),
        Index("idx_agent_tenant_status", "tenant_id", "status"),
        Index("idx_agent_public_key", "public_key"),
    )
    
    def __repr__(self):
        return f"<Agent {self.name} ({self.id})>"


from sqlalchemy import Float, Integer
