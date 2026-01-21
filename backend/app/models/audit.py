"""
Audit Log model - security and compliance
"""

from sqlalchemy import Column, String, DateTime, ForeignKey, Index, JSON, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid

from ..core.database import Base


class AuditLog(Base):
    """
    Audit Log - comprehensive logging for compliance and security
    Tracks all important actions in the system
    """
    __tablename__ = "audit_logs"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Who did it
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    user_email = Column(String(255), nullable=True)
    
    # What action
    action = Column(String(255), nullable=False, index=True)
    # Examples: agent:created, agent:executed, workflow:modified, user:added, billing:invoice_generated
    
    # What changed
    resource_type = Column(String(100), nullable=False)  # agent, workflow, user, etc.
    resource_id = Column(PG_UUID(as_uuid=True), nullable=False, index=True)
    resource_name = Column(String(255), nullable=True)
    
    # Details
    changes = Column(JSON, nullable=True)  # {"field": {"old": value, "new": value}}
    metadata = Column(JSON, default=dict, nullable=False)  # Additional context
    
    # Request context
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(255), nullable=True)
    
    # Status
    success = Column(Boolean, default=True, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_audit_tenant_action", "tenant_id", "action"),
        Index("idx_audit_resource", "resource_type", "resource_id"),
        Index("idx_audit_user", "user_id"),
        Index("idx_audit_created", "created_at"),
    )
    
    def __repr__(self):
        return f"<AuditLog {self.action} on {self.resource_type}>"
