"""
Alert Manager - PostgreSQL-backed alert rules
Evaluates metrics against alert_rules and writes alerts into alerts table.
"""

import logging
from datetime import datetime
import json
from pathlib import Path
import sys

# Add project root
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.db_postgres import db as postgres_db

logger = logging.getLogger(__name__)

class AlertManagerPostgres:
    def __init__(self, device_id=None):
        self.device_id = device_id
        self.alert_rules = []
        self.load_alert_rules()

    def load_alert_rules(self):
        """Load all enabled alert rules from PostgreSQL."""
        try:
            sql = """
                SELECT rule_id, name, metric_type, condition, threshold, severity, enabled
                FROM alert_rules
                WHERE enabled = TRUE
                ORDER BY metric_type, threshold;
            """
            rows = postgres_db.execute_query(sql)
            self.alert_rules = rows or []
            logger.info(f"✅ Loaded {len(self.alert_rules)} alert rules from PostgreSQL")
        except Exception as e:
            logger.error(f"Failed to load alert rules: {e}", exc_info=True)
            self.alert_rules = []

    def _compare(self, value, condition, threshold):
        """Apply the condition string to value and threshold."""
        try:
            if condition == ">":
                return value > threshold
            if condition == ">=":
                return value >= threshold
            if condition == "<":
                return value < threshold
            if condition == "<=":
                return value <= threshold
            if condition == "==":
                return value == threshold
            if condition == "!=":
                return value != threshold
        except Exception as e:
            logger.error(f"Comparison error ({value} {condition} {threshold}): {e}", exc_info=True)
        return False

    def check_thresholds(self, metrics):
        """
        Check current metrics against alert rules and create alerts if thresholds are crossed.
        metrics: dict with keys like cpu_percent, memory_percent, disk_percent.
        """
        if not metrics:
            return []

        triggered_alerts = []

        # Map metric_type -> current value from metrics dict
        metric_map = {
            "cpu": metrics.get("cpu_percent"),
            "memory": metrics.get("memory_percent"),
            "disk": metrics.get("disk_percent"),
        }

        for rule in self.alert_rules:
            metric_type = rule.get("metric_type")
            condition = rule.get("condition")
            threshold = float(rule.get("threshold", 0.0))
            severity = rule.get("severity")
            rule_id = rule.get("rule_id")
            rule_name = rule.get("name")

            current_value = metric_map.get(metric_type)
            if current_value is None:
                continue

            if self._compare(current_value, condition, threshold):
                # Build alert title/message
                title = f"{metric_type.upper()} Alert - {metrics.get('device_name', 'Unknown Device')}"
                message = f"{metric_type.upper()} is {current_value:.1f}% (threshold: {threshold:.1f}%)"

                context = {
                    "value": float(current_value),
                    "threshold": float(threshold),
                    "rule_name": rule_name,
                    "metric_type": metric_type,
                }

                try:
                    insert_sql = """
                        INSERT INTO alerts (
                            rule_id,
                            source,
                            metric_type,
                            severity,
                            title,
                            message,
                            context,
                            status,
                            detected_at
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, 'active', NOW())
                        RETURNING alert_id;
                    """
                    rows = postgres_db.execute_query(insert_sql, (
                        rule_id,
                        metrics.get("device_name", "Unknown"),
                        metric_type,
                        severity,
                        title,
                        message,
                        json.dumps(context),
                    ))

                    if rows and len(rows) > 0 and "alert_id" in rows[0]:
                        alert_id = rows[0]["alert_id"]
                        logger.info(
                            f"🚨 Alert created (ID: {alert_id}) "
                            f"{metric_type}={current_value:.1f}% "
                            f"(threshold={threshold:.1f}%, severity={severity})"
                        )
                        triggered_alerts.append({
                            "alert_id": alert_id,
                            "rule_id": rule_id,
                            "metric_type": metric_type,
                            "severity": severity,
                            "value": current_value,
                            "threshold": threshold,
                        })
                    else:
                        logger.warning("⚠️ Alert insert returned no alert_id")

                except Exception as e:
                    logger.error(f"Failed to insert alert for rule {rule_id}: {e}", exc_info=True)

        return triggered_alerts
