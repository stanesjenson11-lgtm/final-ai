"""
Billing and Usage models
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Index, Enum as SQLEnum, Float, Integer
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
import uuid
from enum import Enum

from ..core.database import Base


class BillingMetricType(str, Enum):
    """Types of billable metrics"""
    TOKENS = "tokens"
    EXECUTIONS = "executions"
    GPU_SECONDS = "gpu_seconds"
    API_CALLS = "api_calls"


class UsageRecord(Base):
    """
    Usage Record - tracks consumption for billing
    Recorded in real-time during agent/workflow execution
    """
    __tablename__ = "usage_records"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # What was used
    metric_type = Column(SQLEnum(BillingMetricType), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    
    # Associated execution
    execution_id = Column(PG_UUID(as_uuid=True), ForeignKey("executions.id"), nullable=True)
    agent_id = Column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=True)
    
    # Cost calculation
    unit_price = Column(Float, nullable=False)  # Price per unit
    total_cost = Column(Float, nullable=False)  # Amount * unit_price
    
    # Tracking
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    billing_period = Column(String(10), nullable=False)  # "2024-01" format
    
    # Indexes
    __table_args__ = (
        Index("idx_usage_tenant", "tenant_id"),
        Index("idx_usage_period", "billing_period"),
        Index("idx_usage_created", "created_at"),
    )
    
    def __repr__(self):
        return f"<UsageRecord {self.metric_type} x{self.amount}>"


class BillingInvoice(Base):
    """
    Billing Invoice - monthly invoices for tenants
    """
    __tablename__ = "billing_invoices"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(PG_UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Invoice details
    invoice_number = Column(String(50), unique=True, nullable=False)
    billing_period = Column(String(10), nullable=False)  # "2024-01" format
    
    # Costs
    subtotal = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0.0, nullable=False)
    total_amount = Column(Float, nullable=False)
    
    # Status
    status = Column(String(20), default="draft", nullable=False)  # draft, issued, paid, overdue
    paid_at = Column(DateTime, nullable=True)
    due_date = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    issued_at = Column(DateTime, nullable=True)
    
    # Indexes
    __table_args__ = (
        Index("idx_invoice_tenant", "tenant_id"),
        Index("idx_invoice_period", "billing_period"),
        Index("idx_invoice_status", "status"),
    )
    
    def __repr__(self):
        return f"<Invoice {self.invoice_number}>"
