"""
User model - authentication and multi-tenancy
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Index, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid
from enum import Enum

from ..core.database import Base


class UserRole(str, Enum):
    """User roles in the system"""
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    VIEWER = "VIEWER"
    AGENT = "AGENT"


class User(Base):
    """
    User model with tenant association
    IMPORTANT: Every user is scoped to a single tenant
    """
    __tablename__ = "users"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Tenant relationship - every user belongs to exactly one tenant
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # User info
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    
    # Role within tenant
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_user_tenant_email", "tenant_id", "email"),
        Index("idx_user_tenant_active", "tenant_id", "is_active"),
    )
    
    def __repr__(self):
        return f"<User {self.email} - {self.role}>"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() if self.first_name else self.email
