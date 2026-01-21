"""
API Key model - for service-to-service authentication
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Index, JSON, Integer, Date, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid

from ..core.database import Base


class APIKey(Base):
    """
    API Key model - allows programmatic access to agents and workflows
    API keys are scoped to a tenant and have specific permissions
    """
    __tablename__ = "api_keys"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    created_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # API Key details
    name = Column(String(255), nullable=False)
    key_hash = Column(String(255), unique=True, nullable=False, index=True)  # Hashed key
    key_prefix = Column(String(20), nullable=False)  # First 20 chars for display
    
    # Permissions - what can this key do?
    permissions = Column(JSON, default=list, nullable=False)  # ["agent:execute", "workflow:read", ...]
    
    # Scoping - which agents/workflows can this key access?
    agent_ids = Column(JSON, default=list, nullable=False)  # Empty = all agents in tenant
    
    # Rate limiting
    rate_limit_per_minute = Column(Integer, default=1000, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    # Tracking
    last_used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)  # Optional expiration
    
    # Indexes
    __table_args__ = (
        Index("idx_api_key_tenant", "tenant_id"),
        Index("idx_api_key_active", "is_active"),
    )
    
    def __repr__(self):
        return f"<APIKey {self.key_prefix}... ({self.name})>"


from sqlalchemy import Integer, JSON
