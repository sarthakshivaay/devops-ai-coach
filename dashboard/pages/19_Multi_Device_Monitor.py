import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.db_postgres import db
from utils.error_handlers import safe_db_query, ensure_data
from utils.ui_helpers import render_user_header
from utils.session_handler import require_login, get_current_user

st.set_page_config(page_title="Multi-Device Monitor", page_icon="🖥️", layout="wide")
render_user_header()

# Require login
require_login()

st.title("🖥️ Multi-Device Monitor")
st.write("Real-time status and resource usage across all active devices.")
st.write("---")

# Auto-refresh
auto_refresh = st.checkbox("Auto-refresh (5s)", value=True)
if auto_refresh:
    import time
    time.sleep(5)
    st.rerun()

# Load active devices
devices = db.execute_query(
    """
    SELECT device_id, device_name, device_type, status, last_heartbeat
    FROM devices
    WHERE is_active = TRUE
    ORDER BY device_name
    """
)

if not devices:
    st.warning("No devices registered yet.")
    st.stop()

st.subheader(f"📡 Connected Devices: {len(devices)}")

# Per-device status cards
cols = st.columns(min(3, len(devices)))
for idx, device in enumerate(devices):
    with cols[idx % len(cols)]:
        device_id = device["device_id"]

        latest = db.execute_query(
            """
            SELECT cpu_percent, memory_percent, disk_percent, timestamp
            FROM metrics
            WHERE device_id = %s
            ORDER BY timestamp DESC
            LIMIT 1;
            """,
            (device_id,),
        )

        now = datetime.now()

        # Decide status using last_heartbeat when available, else last metric timestamp
        if device.get("last_heartbeat"):
            diff_seconds = (now - device["last_heartbeat"]).total_seconds()
        elif latest:
            diff_seconds = (now - latest[0]["timestamp"]).total_seconds()
        else:
            diff_seconds = None

        if diff_seconds is None:
            status_label = "🔴 NO DATA"
        elif diff_seconds < 60:
            status_label = "🟢 ONLINE"
        elif diff_seconds < 300:
            status_label = "🟡 SLOW"
        else:
            status_label = "🔴 OFFLINE"

        with st.container(border=True):
            st.write(f"**{device['device_name']}**")
            st.caption(f"{device.get('device_type', 'Unknown')} • {status_label}")

            if latest:
                m = latest[0]
                cpu = float(m.get("cpu_percent") or 0)
                mem = float(m.get("memory_percent") or 0)
                disk = float(m.get("disk_percent") or 0)
                st.write(f"CPU: {cpu:.0f}% | Mem: {mem:.0f}% | Disk: {disk:.0f}%")
            else:
                st.write("No recent metrics available")

st.divider()
st.subheader("📊 Device Comparison")

comparison = db.execute_query(
    """
    SELECT d.device_name, m.cpu_percent, m.memory_percent, m.disk_percent
    FROM devices d
    LEFT JOIN LATERAL (
        SELECT *
        FROM metrics
        WHERE device_id = d.device_id
        ORDER BY timestamp DESC
        LIMIT 1
    ) m ON TRUE
    WHERE d.is_active = TRUE
    ORDER BY d.device_name;
    """
)

if comparison:
    df = pd.DataFrame(
        [
            {
                "Device": r["device_name"],
                "CPU %": float(r["cpu_percent"] or 0),
                "Memory %": float(r["memory_percent"] or 0),
                "Disk %": float(r["disk_percent"] or 0),
            }
            for r in comparison
        ]
    )

    fig = go.Figure(
        data=[
            go.Bar(name="CPU %", x=df["Device"], y=df["CPU %"]),
            go.Bar(name="Memory %", x=df["Device"], y=df["Memory %"]),
            go.Bar(name="Disk %", x=df["Device"], y=df["Disk %"]),
        ]
    )

    fig.update_layout(
        title="Current Resource Usage by Device",
        barmode="group",
        yaxis_title="Usage %",
        yaxis=dict(range=[0, 100]),
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No recent metrics available for comparison across devices.")

st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
