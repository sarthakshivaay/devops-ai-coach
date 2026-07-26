from typing import List


ADMIN = "admin"
OPERATOR = "operator"
VIEWER = "viewer"
INTEGRATION_BOT = "integration_bot"


def has_role(user_role: str, allowed_roles: List[str]) -> bool:
    if not user_role:
        return False
    return user_role in allowed_roles
