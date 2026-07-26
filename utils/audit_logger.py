from typing import Optional, Dict, Any
from sqlalchemy import text
from config.database import engine


def log_action(
    user_id: Optional[int],
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    status: str = "success",
    message: str = "",
):
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO audit_log (user_id, action, resource_type, resource_id, status, error_message)
                VALUES (:user_id, :action, :rtype, :rid, :status, :msg)
                """
            ),
            {
                "user_id": user_id,
                "action": action,
                "rtype": resource_type,
                "rid": resource_id,
                "status": status,
                "msg": message,
            },
        )


def list_audit_logs(limit: int = 50):
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT log_id, user_id, action, resource_type, resource_id,
                       status, error_message, timestamp
                FROM audit_log
                ORDER BY timestamp DESC
                LIMIT :limit
                """
            ),
            {"limit": limit},
        ).mappings().all()
    return [dict(r) for r in rows]
