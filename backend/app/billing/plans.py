"""
Billing Plans - subscription plan definitions
"""

from enum import Enum
from typing import Dict, Any


class PlanType(str, Enum):
    """Available plans"""
    STARTER = "starter"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class BillingPlans:
    """Billing plan definitions and features"""
    
    PLANS: Dict[str, Dict[str, Any]] = {
        PlanType.STARTER.value: {
            "name": "Starter",
            "price": 29,  # per month
            "max_agents": 5,
            "max_workflows": 10,
            "max_monthly_executions": 10000,
            "max_monthly_tokens": 1000000,
            "max_monthly_gpu_seconds": 3600,  # 1 hour
            "features": [
                "Local LLM support",
                "Basic memory management",
                "Email skill",
                "Community support",
            ],
            "support_level": "community",
        },
        PlanType.PRO.value: {
            "name": "Pro",
            "price": 99,  # per month
            "max_agents": 50,
            "max_workflows": 100,
            "max_monthly_executions": 100000,
            "max_monthly_tokens": 10000000,
            "max_monthly_gpu_seconds": 36000,  # 10 hours
            "features": [
                "All Starter features",
                "Advanced memory (vector DB)",
                "HTTP skill",
                "Custom skills",
                "Advanced analytics",
                "Priority support",
            ],
            "support_level": "email",
        },
        PlanType.ENTERPRISE.value: {
            "name": "Enterprise",
            "price": None,  # Custom pricing
            "max_agents": None,  # Unlimited
            "max_workflows": None,  # Unlimited
            "max_monthly_executions": None,  # Unlimited
            "max_monthly_tokens": None,  # Unlimited
            "max_monthly_gpu_seconds": None,  # Unlimited
            "features": [
                "All Pro features",
                "Unlimited agents and workflows",
                "Custom integrations",
                "Dedicated account manager",
                "SLA guarantees",
                "24/7 phone support",
                "Advanced security options",
                "On-premise deployment",
            ],
            "support_level": "phone",
        },
    }
    
    @classmethod
    def get_plan(cls, plan_type: str) -> Dict[str, Any]:
        """Get plan details"""
        return cls.PLANS.get(plan_type, cls.PLANS[PlanType.STARTER.value])
    
    @classmethod
    def get_all_plans(cls) -> Dict[str, Dict[str, Any]]:
        """Get all available plans"""
        return cls.PLANS.copy()
    
    @classmethod
    def can_create_agent(cls, plan: str, current_count: int) -> bool:
        """Check if plan allows creating another agent"""
        plan_info = cls.get_plan(plan)
        max_agents = plan_info.get("max_agents")
        
        if max_agents is None:
            return True
        
        return current_count < max_agents
    
    @classmethod
    def can_create_workflow(cls, plan: str, current_count: int) -> bool:
        """Check if plan allows creating another workflow"""
        plan_info = cls.get_plan(plan)
        max_workflows = plan_info.get("max_workflows")
        
        if max_workflows is None:
            return True
        
        return current_count < max_workflows
    
    @classmethod
    def has_feature(cls, plan: str, feature: str) -> bool:
        """Check if plan has a specific feature"""
        plan_info = cls.get_plan(plan)
        return feature in plan_info.get("features", [])
