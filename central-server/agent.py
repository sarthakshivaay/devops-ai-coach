#!/usr/bin/env python3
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
except KeyboardInterrupt: print("\n👋 Stopped")
