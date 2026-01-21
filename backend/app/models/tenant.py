"""
Tenant model - multi-tenancy support
"""

from sqlalchemy import Column, String, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid
from enum import Enum

from ..core.database import Base


class PlanType(str, Enum):
    """Subscription plan types"""
    STARTER = "starter"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class Tenant(Base):
    """
    Tenant model for multi-tenancy support
    Every user, agent, and workflow belongs to a tenant
    """
    __tablename__ = "tenants"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(String(1000), nullable=True)
    plan = Column(SQLEnum(PlanType), default=PlanType.STARTER, nullable=False)
    
    # Contact info
    email = Column(String(255), nullable=False)
    
    # Subscription tracking
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    def __repr__(self):
        return f"<Tenant {self.id} - {self.name}>"


# Import Boolean for missing import
from sqlalchemy import Boolean
