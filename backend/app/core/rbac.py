"""
Role-Based Access Control (RBAC)
Enterprise-grade permission management
"""

from enum import Enum
from typing import List, Set
from functools import wraps
import logging

logger = logging.getLogger(__name__)


class Role(str, Enum):
    """User roles in the system"""
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    VIEWER = "VIEWER"
    AGENT = "AGENT"  # Service-to-service


class Permission(str, Enum):
    """Available permissions"""
    # Agents
    CREATE_AGENT = "create:agent"
    READ_AGENT = "read:agent"
    UPDATE_AGENT = "update:agent"
    DELETE_AGENT = "delete:agent"
    EXECUTE_AGENT = "execute:agent"
    
    # Workflows
    CREATE_WORKFLOW = "create:workflow"
    READ_WORKFLOW = "read:workflow"
    UPDATE_WORKFLOW = "update:workflow"
    DELETE_WORKFLOW = "delete:workflow"
    EXECUTE_WORKFLOW = "execute:workflow"
    
    # Billing
    VIEW_BILLING = "read:billing"
    MANAGE_BILLING = "manage:billing"
    
    # Analytics
    VIEW_ANALYTICS = "read:analytics"
    
    # Users
    MANAGE_USERS = "manage:users"
    MANAGE_ROLES = "manage:roles"
    
    # API Keys
    CREATE_API_KEY = "create:api_key"
    DELETE_API_KEY = "delete:api_key"
    
    # Admin
    ADMIN_ALL = "*"


# Role to permissions mapping
ROLE_PERMISSIONS: dict = {
    Role.OWNER: {
        Permission.ADMIN_ALL,  # Owner has all permissions
    },
    Role.ADMIN: {
        Permission.CREATE_AGENT,
        Permission.READ_AGENT,
        Permission.UPDATE_AGENT,
        Permission.DELETE_AGENT,
        Permission.EXECUTE_AGENT,
        Permission.CREATE_WORKFLOW,
        Permission.READ_WORKFLOW,
        Permission.UPDATE_WORKFLOW,
        Permission.DELETE_WORKFLOW,
        Permission.EXECUTE_WORKFLOW,
        Permission.VIEW_BILLING,
        Permission.VIEW_ANALYTICS,
        Permission.MANAGE_USERS,
        Permission.CREATE_API_KEY,
        Permission.DELETE_API_KEY,
    },
    Role.VIEWER: {
        Permission.READ_AGENT,
        Permission.READ_WORKFLOW,
        Permission.VIEW_BILLING,
        Permission.VIEW_ANALYTICS,
    },
    Role.AGENT: {
        Permission.EXECUTE_AGENT,
        Permission.EXECUTE_WORKFLOW,
    },
}


class RBAC:
    """RBAC manager for permission checking"""
    
    @staticmethod
    def has_permission(role: Role, permission: Permission) -> bool:
        """
        Check if a role has a specific permission
        
        Args:
            role: User role
            permission: Required permission
        
        Returns:
            True if role has permission
        """
        if role not in ROLE_PERMISSIONS:
            return False
        
        permissions = ROLE_PERMISSIONS[role]
        
        # Owner/Admin wildcard check
        if Permission.ADMIN_ALL in permissions:
            return True
        
        return permission in permissions
    
    @staticmethod
    def get_role_permissions(role: Role) -> Set[Permission]:
        """Get all permissions for a role"""
        if role not in ROLE_PERMISSIONS:
            return set()
        
        perms = ROLE_PERMISSIONS[role].copy()
        
        # Remove wildcard if present and expand to all permissions
        if Permission.ADMIN_ALL in perms:
            perms.remove(Permission.ADMIN_ALL)
            perms.update(Permission)  # Add all permissions
        
        return perms
    
    @staticmethod
    def check_permission(required_permission: Permission):
        """
        Decorator to check permission on route
        Usage:
            @router.get("/agents")
            @check_permission(Permission.READ_AGENT)
            async def list_agents(current_user: User = Depends(get_current_user)):
                ...
        """
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # This will be called with current_user in kwargs
                current_user = kwargs.get("current_user")
                
                if not current_user:
                    raise PermissionError("User not authenticated")
                
                user_role = Role(current_user.role)
                
                if not RBAC.has_permission(user_role, required_permission):
                    logger.warning(
                        f"User {current_user.id} denied permission {required_permission}"
                    )
                    raise PermissionError(
                        f"User does not have permission: {required_permission}"
                    )
                
                return await func(*args, **kwargs)
            
            return wrapper
        
        return decorator


def create_default_roles():
    """
    Create default roles in database
    Run during initialization
    """
    return {
        "OWNER": {
            "name": "Owner",
            "description": "Full access to all resources",
            "permissions": list(Permission),
        },
        "ADMIN": {
            "name": "Administrator",
            "description": "Can create, edit, and execute agents/workflows",
            "permissions": [p for p in Permission if p != Permission.ADMIN_ALL],
        },
        "VIEWER": {
            "name": "Viewer",
            "description": "Read-only access",
            "permissions": [Permission.READ_AGENT, Permission.READ_WORKFLOW, Permission.VIEW_BILLING],
        },
        "AGENT": {
            "name": "Service Agent",
            "description": "Service-to-service access",
            "permissions": [Permission.EXECUTE_AGENT, Permission.EXECUTE_WORKFLOW],
        },
    }
