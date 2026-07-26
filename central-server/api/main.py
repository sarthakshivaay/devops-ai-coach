"""
Central Monitoring Server - DevOps AI Coach
"""

from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn
import sqlite3
import json
import time
import psutil
import requests
import socket
import platform
import os
import sys
from datetime import datetime

# Database setup
DB_PATH = "monitoring.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS devices
                 (id INTEGER PRIMARY KEY, device_id TEXT, device_name TEXT, platform TEXT, cpu_count INTEGER, total_memory_gb REAL, last_seen TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS metrics
                 (id INTEGER PRIMARY KEY, device_id TEXT, timestamp TEXT, cpu_percent REAL, memory_percent REAL, disk_percent REAL, load_avg_1min REAL, network_bytes_sent INTEGER, network_bytes_recv INTEGER)''')
    conn.commit()
    conn.close()

# Initialize FastAPI app
app = FastAPI()

# Setup Page Routes
from fastapi import Request
from fastapi.responses import HTMLResponse
from api.static_page import get_setup_page

@app.get("/setup", response_class=HTMLResponse)
async def setup_page(request: Request):
    """Device setup page"""
    return get_setup_page(request)

@app.on_event("startup")
def startup_event():
    init_db()
    print("✅ Central Server started - Database initialized")

@app.get("/fleet/status")
async def fleet_status():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT device_id, last_seen FROM devices")
    devices = c.fetchall()
    conn.close()
    return {"fleet_status": [{"device_id": d[0], "last_seen": d[1]} for d in devices]}

@app.get("/devices")
async def get_devices():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT device_id, device_name, platform, cpu_count, total_memory_gb, last_seen FROM devices")
    devices = c.fetchall()
    conn.close()
    return {"devices": [{"device_id": d[0], "device_name": d[1], "platform": d[2], "cpu_count": d[3], "total_memory_gb": d[4], "last_seen": d[5]} for d in devices]}

@app.post("/devices/register")
async def register_device(device: dict):
    device_id = device.get("device_id")
    device_name = device.get("device_name")
    platform = device.get("platform")
    cpu_count = device.get("cpu_count")
    total_memory_gb = device.get("total_memory_gb")
    last_seen = datetime.now().isoformat()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO devices (device_id, device_name, platform, cpu_count, total_memory_gb, last_seen) VALUES (?, ?, ?, ?, ?, ?)", (device_id, device_name, platform, cpu_count, total_memory_gb, last_seen))
    conn.commit()
    conn.close()
    return {"message": f"Device {device_id} registered successfully"}

@app.get("/metrics/{device_id}")
async def get_metrics(device_id: str, limit: int = 100):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT timestamp, cpu_percent, memory_percent, disk_percent, load_avg_1min, network_bytes_sent, network_bytes_recv FROM metrics WHERE device_id = ? ORDER BY timestamp DESC LIMIT ?", (device_id, limit))
    metrics = c.fetchall()
    conn.close()
    return {"metrics": [{"timestamp": m[0], "cpu_percent": m[1], "memory_percent": m[2], "disk_percent": m[3], "load_avg_1min": m[4], "network_bytes_sent": m[5], "network_bytes_recv": m[6]} for m in metrics]}

@app.post("/metrics/submit")
async def submit_metrics(metrics: dict):
    device_id = metrics.get("device_id")
    cpu_percent = metrics.get("cpu_percent")
    memory_percent = metrics.get("memory_percent")
    disk_percent = metrics.get("disk_percent")
    load_avg_1min = metrics.get("load_avg_1min")
    network_bytes_sent = metrics.get("network_bytes_sent")
    network_bytes_recv = metrics.get("network_bytes_recv")
    timestamp = datetime.now().isoformat()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO metrics (device_id, timestamp, cpu_percent, memory_percent, disk_percent, load_avg_1min, network_bytes_sent, network_bytes_recv) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (device_id, timestamp, cpu_percent, memory_percent, disk_percent, load_avg_1min, network_bytes_sent, network_bytes_recv))
    conn.commit()
    conn.close()
    return {"message": f"Metrics for {device_id} submitted successfully"}

@app.get("/download/agent")
async def download_agent():
    """Download agent"""
    agent = '''#!/usr/bin/env python3
import psutil, requests, time, socket, platform, sys
SERVER = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
DEVICE_ID = f"{platform.system().lower()}-{socket.gethostname()}"
print(f"🚀 Agent: {DEVICE_ID} -> {SERVER}")
def reg():
    r = requests.post(f"{SERVER}/devices/register", json={"device_id": DEVICE_ID, "device_name": socket.gethostname(), "platform": platform.system().lower(), "cpu_count": psutil.cpu_count(), "total_memory_gb": round(psutil.virtual_memory().total/1e9, 2)})
    print(f"✅ {r.json()['message']}")
def send():
    c, m = psutil.cpu_percent(1), psutil.virtual_memory().percent
    requests.post(f"{SERVER}/metrics/submit", json={"device_id": DEVICE_ID, "cpu_percent": c, "memory_percent": m, "disk_percent": psutil.disk_usage('/').percent, "load_avg_1min": psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0, "network_bytes_sent": psutil.net_io_counters().bytes_sent, "network_bytes_recv": psutil.net_io_counters().bytes_recv})
    print(f"[{time.strftime('%H:%M:%S')}] ✓ CPU:{c:.1f}% Mem:{m:.1f}%")
try:
    reg()
    while True: send(); time.sleep(30)
except KeyboardInterrupt: print("\\n👋 Stopped")
'''
    return Response(content=agent, media_type="text/x-python", headers={"Content-Disposition": "attachment; filename=devops_agent.py"})

# Main execution
if __name__ == "__main__":
    register_device()
    print("📊 Starting metrics collection (every 30 seconds)...")
    print("Press Ctrl+C to stop")
    print()
    
    try:
        while True:
            send_metrics()
            time.sleep(30)
    except KeyboardInterrupt:
        print("\\n\\n👋 Agent stopped by user\\n")
