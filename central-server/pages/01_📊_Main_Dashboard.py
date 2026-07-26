import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px

st.set_page_config(page_title="DevOps AI Coach", layout="wide")

DB_PATH = "monitoring.db"

@st.cache_resource
def get_connection():
    return sqlite3.connect(DB_PATH)

def get_devices():
    conn = get_connection()
    query = "SELECT device_id, device_name, platform, cpu_count, total_memory_gb, last_seen FROM devices"
    df = pd.read_sql_query(query, conn)
    return df

def get_latest_metrics(device_id, limit=100):
    conn = get_connection()
    query = "SELECT timestamp, cpu_percent, memory_percent, disk_percent, load_avg_1min FROM metrics WHERE device_id = ? ORDER BY timestamp DESC LIMIT ?"
    df = pd.read_sql_query(query, conn, params=(device_id, limit))
    return df

# Header
st.markdown("""
<style>
.header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
}
</style>
<div class="header">
<h1>🚀 DevOps AI Coach</h1>
<p>Enterprise-grade fleet monitoring</p>
</div>
""", unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "💻 Devices", "📈 Analytics", "⚙️ Settings"])

with tab1:
    st.subheader("Fleet Status")
    devices = get_devices()
    
    if len(devices) == 0:
        st.warning("No devices registered yet. Visit http://localhost:8000/setup to add devices.")
    else:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Devices", len(devices))
        with col2:
            online_count = sum(1 for _, d in devices.iterrows() if (datetime.fromisoformat(d['last_seen']) > datetime.now() - timedelta(minutes=2)))
            st.metric("Online", online_count)
        with col3:
            st.metric("Offline", len(devices) - online_count)
        with col4:
            st.metric("Total CPU Cores", int(devices['cpu_count'].sum()))
        
        st.markdown("---")
        st.subheader("Live Device Status")
        
        for idx, device in devices.iterrows():
            last_seen = datetime.fromisoformat(device['last_seen'])
            is_online = last_seen > datetime.now() - timedelta(minutes=2)
            status = "🟢 Online" if is_online else "🔴 Offline"
            
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.write(f"**{device['device_name']}** ({device['platform'].upper()}) {status}")
            with col2:
                st.caption(f"{int(device['cpu_count'])} cores • {device['total_memory_gb']}GB RAM")
            with col3:
                metrics = get_latest_metrics(device['device_id'], limit=1)
                if not metrics.empty:
                    latest = metrics.iloc[0]
                    st.write(f"CPU: {latest['cpu_percent']:.1f}% | Mem: {latest['memory_percent']:.1f}%")

with tab2:
    st.subheader("Device Details")
    devices = get_devices()
    
    if len(devices) > 0:
        device_names = [f"{d} ({devices[devices['device_id']==d]['device_name'].values[0]})" for d in devices['device_id']]
        selected = st.selectbox("Select Device", devices['device_id'].tolist(), format_func=lambda x: device_names[devices['device_id'].tolist().index(x)])
        
        device = devices[devices['device_id'] == selected].iloc[0]
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Platform", device['platform'].upper())
        with col2:
            st.metric("CPU Cores", int(device['cpu_count']))
        with col3:
            st.metric("Memory", f"{device['total_memory_gb']:.1f}GB")
        with col4:
            st.metric("Last Seen", device['last_seen'][-8:])
        
        st.subheader("Performance Metrics (Last Hour)")
        metrics = get_latest_metrics(selected, limit=100)
        
        if not metrics.empty:
            metrics['timestamp'] = pd.to_datetime(metrics['timestamp'])
            metrics = metrics.sort_values('timestamp')
            
            fig = px.line(metrics, x='timestamp', y=['cpu_percent', 'memory_percent', 'disk_percent'],
                         title="CPU, Memory, Disk Usage",
                         labels={'value': 'Percentage (%)', 'timestamp': 'Time'})
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No devices available")

with tab3:
    st.subheader("Fleet Analytics")
    devices = get_devices()
    
    if len(devices) > 0:
        metrics_list = []
        for device_id in devices['device_id']:
            metrics = get_latest_metrics(device_id, limit=1)
            if not metrics.empty:
                metrics_list.append(metrics.iloc[0])
        
        if metrics_list:
            metrics_df = pd.DataFrame(metrics_list)
            avg_cpu = metrics_df['cpu_percent'].mean()
            avg_mem = metrics_df['memory_percent'].mean()
            avg_disk = metrics_df['disk_percent'].mean()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Avg CPU", f"{avg_cpu:.1f}%")
            with col2:
                st.metric("Avg Memory", f"{avg_mem:.1f}%")
            with col3:
                st.metric("Avg Disk", f"{avg_disk:.1f}%")

with tab4:
    st.subheader("Professional Setup")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📥 Add New Device")
        st.code("Visit: http://localhost:8000/setup\nClick: Download Agent\nRun: python3 devops_agent.py http://localhost:8000")
    
    with col2:
        st.markdown("### 🔗 API Documentation")
        st.code("http://localhost:8000/docs")
    
    st.markdown("---")
    st.markdown("### 📊 Configuration")
    st.json({
        "server": "http://localhost:8000",
        "database": "monitoring.db",
        "devices": len(devices) if len(devices) > 0 else 0
    })
