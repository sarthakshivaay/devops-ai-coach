import json
from typing import Optional, Dict, Any
from sqlalchemy import text
from config.database import engine


def create_alert(
    source: str,
    metric_type: str,
    severity: str,
    title: str,
    message: str,
    context: Optional[Dict[str, Any]] = None,
    rule_id: Optional[int] = None,
):
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO alerts (rule_id, source, metric_type, severity, title, message, context)
                VALUES (:rule_id, :source, :metric_type, :severity, :title, :message, :context)
                """
            ),
            {
                "rule_id": rule_id,
                "source": source,
                "metric_type": metric_type,
                "severity": severity,
                "title": title,
                "message": message,
                "context": json.dumps(context or {}),
            },
        )
