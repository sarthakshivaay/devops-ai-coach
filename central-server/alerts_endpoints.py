from fastapi import APIRouter, HTTPException
from typing import Optional
import sqlite3
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["alerts"])

@router.get("/alerts")
async def get_alerts(
    severity: Optional[str] = None,
    device_name: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    """Get alerts with filtering and pagination"""
    try:
        query = "SELECT * FROM alerts WHERE 1=1"
        params = []
        
        if severity:
            query += " AND severity = ?"
            params.append(severity.lower())
        
        if device_name:
            query += " AND device_name = ?"
            params.append(device_name)
        
        # Total count
        count_query = f"SELECT COUNT(*) FROM ({query})"
        conn = sqlite3.connect("./data/metrics_mac.db")
        cursor = conn.cursor()
        cursor.execute(count_query, params)
        total_count = cursor.fetchone()[0]
        
        # Paginated results
        query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, params)
        columns = [desc[0] for desc in cursor.description]
        alerts = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        
        return {
            "alerts": alerts,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/stats")
async def get_alert_stats():
    """Get alert statistics"""
    try:
        conn = sqlite3.connect("./data/metrics_mac.db")
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM alerts")
        total_alerts = cursor.fetchone()[0]
        
        cursor.execute("SELECT severity, COUNT(*) FROM alerts GROUP BY severity")
        by_severity = dict(cursor.fetchall())
        
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE datetime(timestamp) >= datetime('now', '-1 hour')")
        last_hour = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_alerts": total_alerts,
            "critical": by_severity.get("critical", 0),
            "warning": by_severity.get("warning", 0),
            "info": by_severity.get("info", 0),
            "last_hour": last_hour
        }
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
