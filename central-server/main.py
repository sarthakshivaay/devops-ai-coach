"""
Central Monitoring Server - DevOps AI Coach
"""
from fastapi import FastAPI, Request
from typing import Optional
from fastapi.responses import HTMLResponse
import sqlite3
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="DevOps AI Coach")
DB_PATH = "../data/metrics_mac.db"

@app.on_event("startup")
async def startup():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT, device_name TEXT, severity TEXT,
            alert_type TEXT, message TEXT, metric_value REAL, threshold REAL
        )
    """)
    conn.commit()
    conn.close()
    logger.info("✅ Central Server started - Database initialized")

@app.get("/health")
async def health():
    return {"status": "healthy", "version": "5.0"}

@app.get("/setup", response_class=HTMLResponse)
async def setup():
    return "<h1>DevOps AI Coach</h1>"

@app.get("/fleet/status")
async def fleet_status():
    return {"status": "ok"}

@app.get("/devices")
async def get_devices():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT device_name FROM alerts LIMIT 10")
    devices = [{"name": row[0]} for row in cursor.fetchall()]
    conn.close()
    return {"devices": devices}

@app.post("/devices/register")
async def register_device(request: Request):
    return {"status": "registered"}

@app.get("/metrics/{device_id}")
async def get_metrics(device_id: str):
    return {"device_id": device_id}

@app.post("/metrics/submit")
async def submit_metrics(request: Request):
    return {"status": "received"}

@app.get("/download/agent")
async def download_agent():
    return {"url": "/static/agent.py"}

@app.get("/api/alerts")
async def get_alerts(
    severity: Optional[str] = None,
    device_name: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    try:
        query = "SELECT * FROM alerts WHERE 1=1"
        params = []
        
        if severity:
            query += " AND severity = ?"
            params.append(severity.lower())
        
        if device_name:
            query += " AND device_name = ?"
            params.append(device_name)
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        count_query = f"SELECT COUNT(*) FROM ({query})"
        cursor.execute(count_query, params)
        total_count = cursor.fetchone()[0]
        
        query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cursor.execute(query, params)
        columns = [desc[0] for desc in cursor.description]
        alerts = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        
        return {"alerts": alerts, "total_count": total_count, "limit": limit, "offset": offset}
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        return {"error": str(e), "alerts": [], "total_count": 0}

@app.get("/api/alerts/stats")
async def get_alert_stats():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM alerts")
        total_alerts = cursor.fetchone()[0]
        
        cursor.execute("SELECT severity, COUNT(*) FROM alerts GROUP BY severity")
        by_severity = dict(cursor.fetchall())
        
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE datetime(timestamp) >= datetime('now', '-1 hour')")
        last_hour = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE datetime(timestamp) >= datetime('now', '-24 hours')")
        last_24h = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_alerts": total_alerts,
            "critical": by_severity.get("critical", 0),
            "warning": by_severity.get("warning", 0),
            "info": by_severity.get("info", 0),
            "last_hour": last_hour,
            "last_24h": last_24h
        }
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        return {"error": str(e), "total_alerts": 0}
