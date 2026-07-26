import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.db_postgres import db
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="Live Metrics", page_icon="📊", layout="wide")

render_user_header()

# Auth check
if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

st.title("📊 Live System Metrics")
st.markdown("Real-time monitoring dashboard with PostgreSQL data")

# Auto-refresh
auto_refresh = st.checkbox("Auto-refresh (5s)", value=True)
if auto_refresh:
    import time
    time.sleep(5)
    st.rerun()

# Get devices
devices_query = "SELECT device_id, device_name, status, last_heartbeat FROM devices WHERE is_active = TRUE"
devices = db.execute_query(devices_query)

if not devices:
    st.warning("No devices registered yet")
    st.stop()

# Device selector
device_options = {d['device_name']: d['device_id'] for d in devices}
selected_device_name = st.selectbox("Select Device", list(device_options.keys()))
selected_device_id = device_options[selected_device_name]

# Get latest metrics
latest_query = """
SELECT cpu_percent, memory_percent, disk_percent, timestamp
FROM metrics
WHERE device_id = %s
ORDER BY timestamp DESC
LIMIT 1
"""
latest = db.execute_query(latest_query, (selected_device_id,))

if latest:
    latest_metric = latest[0]
    
    # Current metrics display
    st.subheader("🔴 LIVE - Current Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cpu_val = float(latest_metric['cpu_percent'])
        cpu_color = "🔴" if cpu_val > 80 else "🟡" if cpu_val > 60 else "🟢"
        st.metric("CPU Usage", f"{cpu_val:.1f}%", delta=f"{cpu_color}")
    
    with col2:
        mem_val = float(latest_metric['memory_percent'])
        mem_color = "🔴" if mem_val > 85 else "🟡" if mem_val > 70 else "🟢"
        st.metric("Memory Usage", f"{mem_val:.1f}%", delta=f"{mem_color}")
    
    with col3:
        disk_val = float(latest_metric['disk_percent'])
        disk_color = "🔴" if disk_val > 90 else "🟡" if disk_val > 75 else "🟢"
        st.metric("Disk Usage", f"{disk_val:.1f}%", delta=f"{disk_color}")
    
    with col4:
        last_update = latest_metric['timestamp']
        time_diff = (datetime.now() - last_update).total_seconds()
        status_color = "🟢" if time_diff < 60 else "🟡" if time_diff < 300 else "🔴"
        st.metric("Last Update", f"{int(time_diff)}s ago", delta=f"{status_color}")
    
    st.divider()
    
    # Historical data (last hour)
    history_query = """
    SELECT cpu_percent, memory_percent, disk_percent, timestamp
    FROM metrics
    WHERE device_id = %s
    AND timestamp >= NOW() - INTERVAL '1 hour'
    ORDER BY timestamp ASC
    """
    history = db.execute_query(history_query, (selected_device_id,))
    
    if history and len(history) > 1:
        st.subheader("📈 Metrics Trends (Last Hour)")
        
        df = pd.DataFrame(history)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Create plotly charts
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['cpu_percent'],
            name='CPU %',
            line=dict(color='#FF6B6B', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['memory_percent'],
            name='Memory %',
            line=dict(color='#4ECDC4', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['disk_percent'],
            name='Disk %',
            line=dict(color='#95E1D3', width=2)
        ))
        
        fig.update_layout(
            title="System Resource Usage Over Time",
            xaxis_title="Time",
            yaxis_title="Usage (%)",
            yaxis=dict(range=[0, 100]),
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistics
        st.subheader("📊 Statistics (Last Hour)")
        stat_col1, stat_col2, stat_col3 = st.columns(3)
        
        with stat_col1:
            st.write("**CPU**")
            st.write(f"Average: {df['cpu_percent'].mean():.1f}%")
            st.write(f"Max: {df['cpu_percent'].max():.1f}%")
            st.write(f"Min: {df['cpu_percent'].min():.1f}%")
        
        with stat_col2:
            st.write("**Memory**")
            st.write(f"Average: {df['memory_percent'].mean():.1f}%")
            st.write(f"Max: {df['memory_percent'].max():.1f}%")
            st.write(f"Min: {df['memory_percent'].min():.1f}%")
        
        with stat_col3:
            st.write("**Disk**")
            st.write(f"Average: {df['disk_percent'].mean():.1f}%")
            st.write(f"Max: {df['disk_percent'].max():.1f}%")
            st.write(f"Min: {df['disk_percent'].min():.1f}%")
    else:
        st.info("Collecting more data... Check back in a few minutes for trends.")

else:
    st.warning(f"No metrics data for {selected_device_name}")

st.divider()
st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
