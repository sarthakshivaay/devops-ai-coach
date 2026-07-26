"""
Role-Based Access Control (RBAC) for the DevOps AI Coach
"""

from enum import Enum
from typing import List

class Role(str, Enum):
    """System roles"""
    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"

class Permission(str, Enum):
    """System permissions"""
    # User management
    CREATE_USER = "create_user"
    READ_USER = "read_user"
    UPDATE_USER = "update_user"
    DELETE_USER = "delete_user"
    LIST_USERS = "list_users"
    
    # Device management
    CREATE_DEVICE = "create_device"
    READ_DEVICE = "read_device"
    UPDATE_DEVICE = "update_device"
    DELETE_DEVICE = "delete_device"
    LIST_DEVICES = "list_devices"
    
    # Alert management
    READ_ALERT = "read_alert"
    ACKNOWLEDGE_ALERT = "acknowledge_alert"
    RESOLVE_ALERT = "resolve_alert"
    LIST_ALERTS = "list_alerts"
    
    # Metrics
    READ_METRICS = "read_metrics"
    LIST_METRICS = "list_metrics"
    
    # Settings
    READ_SETTINGS = "read_settings"
    UPDATE_SETTINGS = "update_settings"
    
    # Audit
    READ_AUDIT = "read_audit"

# Permission mappings for roles
ROLE_PERMISSIONS = {
    Role.ADMIN: [
        Permission.CREATE_USER,
        Permission.READ_USER,
        Permission.UPDATE_USER,
        Permission.DELETE_USER,
        Permission.LIST_USERS,
        Permission.CREATE_DEVICE,
        Permission.READ_DEVICE,
        Permission.UPDATE_DEVICE,
        Permission.DELETE_DEVICE,
        Permission.LIST_DEVICES,
        Permission.READ_ALERT,
        Permission.ACKNOWLEDGE_ALERT,
        Permission.RESOLVE_ALERT,
        Permission.LIST_ALERTS,
        Permission.READ_METRICS,
        Permission.LIST_METRICS,
        Permission.READ_SETTINGS,
        Permission.UPDATE_SETTINGS,
        Permission.READ_AUDIT,
    ],
    Role.OPERATOR: [
        Permission.READ_USER,
        Permission.LIST_USERS,
        Permission.READ_DEVICE,
        Permission.LIST_DEVICES,
        Permission.READ_ALERT,
        Permission.ACKNOWLEDGE_ALERT,
        Permission.RESOLVE_ALERT,
        Permission.LIST_ALERTS,
        Permission.READ_METRICS,
        Permission.LIST_METRICS,
        Permission.READ_AUDIT,
    ],
    Role.VIEWER: [
        Permission.READ_USER,
        Permission.READ_DEVICE,
        Permission.READ_ALERT,
        Permission.LIST_ALERTS,
        Permission.READ_METRICS,
        Permission.LIST_METRICS,
        Permission.READ_AUDIT,
    ]
}

def get_role_permissions(role: Role) -> List[Permission]:
    """Get all permissions for a role"""
    return ROLE_PERMISSIONS.get(role, [])

def has_permission(role: Role, permission: Permission) -> bool:
    """Check if a role has a specific permission"""
    permissions = get_role_permissions(role)
    return permission in permissions

def check_role_permissions(role: str, required_permissions: List[str]) -> bool:
    """Check if role has all required permissions"""
    try:
        role_enum = Role(role)
        user_permissions = get_role_permissions(role_enum)
        
        for required in required_permissions:
            perm_enum = Permission(required)
            if perm_enum not in user_permissions:
                return False
        
        return True
    except ValueError:
        return False

def get_role_description(role: Role) -> str:
    """Get description for a role"""
    descriptions = {
        Role.ADMIN: "Full system access - can manage users, devices, and settings",
        Role.OPERATOR: "Can acknowledge/resolve alerts, view metrics and devices",
        Role.VIEWER: "Read-only access to all dashboards and reports"
    }
    return descriptions.get(role, "Unknown role")
