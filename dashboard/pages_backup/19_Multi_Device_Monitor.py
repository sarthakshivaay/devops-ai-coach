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
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="Multi-Device Monitor", page_icon="🖥️", layout="wide")
render_user_header()

if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

st.title("🖥️ Multi-Device Monitor")

auto_refresh = st.checkbox("Auto-refresh (5s)", value=True)
if auto_refresh:
    import time
    time.sleep(5)
    st.rerun()

devices = db.execute_query("SELECT device_id, device_name, device_type, status, last_heartbeat FROM devices WHERE is_active = TRUE ORDER BY device_name")

if not devices:
    st.warning("No devices registered yet")
    st.stop()

st.subheader(f"📡 Connected Devices: {len(devices)}")

cols = st.columns(min(3, len(devices)))
for idx, device in enumerate(devices):
    with cols[idx % len(cols)]:
        device_id = device['device_id']
        latest = db.execute_query("""
            SELECT cpu_percent, memory_percent, disk_percent, timestamp
            FROM metrics WHERE device_id = %s ORDER BY timestamp DESC LIMIT 1
        """, (device_id,))
        
        if latest:
            m = latest[0]
            time_diff = (datetime.now() - latest[0]['timestamp']).total_seconds()
            status = "🟢 ONLINE" if time_diff < 60 else "🟡 SLOW" if time_diff < 300 else "🔴 OFFLINE"
            
            with st.container(border=True):
                st.write(f"**{device['device_name']}**")
                st.caption(f"{device['device_type']} • {status}")
                st.write(f"CPU: {m['cpu_percent']:.0f}% | Mem: {m['memory_percent']:.0f}% | Disk: {m['disk_percent']:.0f}%")
        else:
            with st.container(border=True):
                st.write(f"**{device['device_name']}**")
                st.caption(f"{device['device_type']} • 🔴 NO DATA")

st.divider()
st.subheader("📊 Device Comparison")

comparison = db.execute_query("""
    SELECT d.device_name, m.cpu_percent, m.memory_percent, m.disk_percent
    FROM devices d
    LEFT JOIN LATERAL (SELECT * FROM metrics WHERE device_id = d.device_id ORDER BY timestamp DESC LIMIT 1) m ON true
    WHERE d.is_active = TRUE
    ORDER BY d.device_name
""")

if comparison:
    df = pd.DataFrame([{
        'Device': r['device_name'],
        'CPU %': float(r['cpu_percent'] or 0),
        'Memory %': float(r['memory_percent'] or 0),
        'Disk %': float(r['disk_percent'] or 0),
    } for r in comparison])
    
    fig = go.Figure(data=[
        go.Bar(name='CPU %', x=df['Device'], y=df['CPU %']),
        go.Bar(name='Memory %', x=df['Device'], y=df['Memory %']),
        go.Bar(name='Disk %', x=df['Device'], y=df['Disk %']),
    ])
    
    fig.update_layout(title="Current Resource Usage by Device", barmode='group', yaxis_title="Usage %", yaxis=dict(range=[0, 100]), height=400)
    st.plotly_chart(fig, use_container_width=True)

st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
