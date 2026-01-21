"""
Usage Meter - tracks resource usage for billing
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class MetricType(str, Enum):
    """Billable metrics"""
    TOKENS = "tokens"
    EXECUTIONS = "executions"
    GPU_SECONDS = "gpu_seconds"
    API_CALLS = "api_calls"


class UsageMeter:
    """Meters and records resource usage for billing"""
    
    def __init__(self, db_session):
        """
        Initialize usage meter
        
        Args:
            db_session: Database session
        """
        self.db = db_session
    
    async def record_usage(
        self,
        tenant_id: str,
        metric_type: MetricType,
        amount: float,
        execution_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        unit_price: Optional[float] = None
    ) -> bool:
        """
        Record usage of a metric
        
        Args:
            tenant_id: Tenant ID
            metric_type: Type of metric
            amount: Amount used
            execution_id: Associated execution
            agent_id: Associated agent
            unit_price: Price per unit
        
        Returns:
            True if successful
        """
        
        try:
            from ..models.billing import UsageRecord
            
            # Default prices
            prices = {
                MetricType.TOKENS: 0.001,  # $0.001 per 1000 tokens
                MetricType.EXECUTIONS: 0.01,
                MetricType.GPU_SECONDS: 0.0001,
                MetricType.API_CALLS: 0.001,
            }
            
            price = unit_price or prices.get(metric_type, 0.0)
            total_cost = amount * price
            
            # Get current billing period
            now = datetime.utcnow()
            billing_period = f"{now.year}-{now.month:02d}"
            
            # Create usage record
            record = UsageRecord(
                tenant_id=tenant_id,
                metric_type=metric_type,
                amount=amount,
                execution_id=execution_id,
                agent_id=agent_id,
                unit_price=price,
                total_cost=total_cost,
                billing_period=billing_period,
            )
            
            self.db.add(record)
            await self.db.commit()
            
            logger.debug(f"Recorded {metric_type}: {amount} for tenant {tenant_id} (${total_cost})")
            return True
        
        except Exception as e:
            logger.error(f"Error recording usage: {e}")
            return False
    
    async def get_usage(
        self,
        tenant_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        metric_type: Optional[MetricType] = None
    ) -> Dict[str, Any]:
        """
        Get usage for a tenant
        
        Args:
            tenant_id: Tenant ID
            start_date: Start date (default: month start)
            end_date: End date (default: today)
            metric_type: Filter by metric type
        
        Returns:
            Usage stats
        """
        
        try:
            from ..models.billing import UsageRecord
            
            if not start_date:
                now = datetime.utcnow()
                start_date = now.replace(day=1)
            
            if not end_date:
                end_date = datetime.utcnow()
            
            # Query usage records
            query = self.db.query(UsageRecord).filter(
                UsageRecord.tenant_id == tenant_id,
                UsageRecord.created_at >= start_date,
                UsageRecord.created_at <= end_date,
            )
            
            if metric_type:
                query = query.filter(UsageRecord.metric_type == metric_type)
            
            records = query.all()
            
            # Aggregate by metric type
            usage_by_metric = {}
            total_cost = 0.0
            
            for record in records:
                key = record.metric_type.value
                if key not in usage_by_metric:
                    usage_by_metric[key] = {"amount": 0, "cost": 0}
                
                usage_by_metric[key]["amount"] += record.amount
                usage_by_metric[key]["cost"] += record.total_cost
                total_cost += record.total_cost
            
            return {
                "tenant_id": tenant_id,
                "period": f"{start_date.date()} to {end_date.date()}",
                "usage_by_metric": usage_by_metric,
                "total_cost": total_cost,
                "record_count": len(records),
            }
        
        except Exception as e:
            logger.error(f"Error getting usage: {e}")
            return {}
    
    async def check_limits(self, tenant_id: str, plan: str) -> Dict[str, bool]:
        """Check if tenant is within usage limits"""
        
        # Define limits per plan
        limits = {
            "starter": {
                "monthly_cost": 100,
                "monthly_executions": 10000,
                "monthly_api_calls": 50000,
            },
            "pro": {
                "monthly_cost": 500,
                "monthly_executions": 100000,
                "monthly_api_calls": 500000,
            },
            "enterprise": {
                "monthly_cost": float("inf"),
                "monthly_executions": float("inf"),
                "monthly_api_calls": float("inf"),
            },
        }
        
        plan_limits = limits.get(plan, limits["starter"])
        
        # Get current usage
        usage = await self.get_usage(tenant_id)
        
        return {
            "cost_limit": usage.get("total_cost", 0) <= plan_limits["monthly_cost"],
            "execution_limit": usage.get("usage_by_metric", {}).get("executions", {}).get("amount", 0) <= plan_limits["monthly_executions"],
            "api_limit": usage.get("usage_by_metric", {}).get("api_calls", {}).get("amount", 0) <= plan_limits["monthly_api_calls"],
        }
