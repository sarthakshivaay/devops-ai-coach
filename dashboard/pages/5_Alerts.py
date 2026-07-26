"""
Real-Time Alerts Dashboard - Intelligent Threshold Monitoring
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Alerts", page_icon="🚨", layout="wide")

from utils.session_handler import require_login
from utils.db_postgres import db

require_login()

st.title("🚨 Real-Time Alert System")
st.write("Intelligent threshold monitoring across all devices")
st.write("---")

# === ALERT THRESHOLDS ===
st.sidebar.header("⚙️ Alert Configuration")
st.sidebar.write("Set thresholds for automatic alerts:")

cpu_warning = st.sidebar.slider("CPU Warning (%)", 50, 90, 70)
cpu_critical = st.sidebar.slider("CPU Critical (%)", 70, 100, 85)

mem_warning = st.sidebar.slider("Memory Warning (%)", 50, 90, 75)
mem_critical = st.sidebar.slider("Memory Critical (%)", 70, 100, 90)

disk_warning = st.sidebar.slider("Disk Warning (%)", 60, 90, 80)
disk_critical = st.sidebar.slider("Disk Critical (%)", 80, 100, 95)

st.sidebar.write("---")
auto_refresh = st.sidebar.checkbox("🔄 Auto-refresh (30s)", value=False)

try:
    # === FETCH LATEST METRICS ===
    latest_metrics_query = """
        SELECT DISTINCT ON (d.device_id)
            d.device_id,
            d.device_name,
            m.timestamp,
            m.cpu_percent,
            m.memory_percent,
            m.disk_percent,
            m.network_sent_mb,
            m.network_recv_mb
        FROM devices d
        LEFT JOIN metrics m ON d.device_id = m.device_id
        WHERE m.timestamp >= NOW() - INTERVAL '10 minutes'
        ORDER BY d.device_id, m.timestamp DESC
    """
    
    metrics_data = db.execute_query(latest_metrics_query)
    
    if metrics_data:
        df = pd.DataFrame(metrics_data)
        
        # Convert to float
        for col in ['cpu_percent', 'memory_percent', 'disk_percent']:
            df[col] = df[col].astype(float)
        
        # === DETECT ALERTS ===
        alerts = []
        
        for _, row in df.iterrows():
            device = row['device_name']
            timestamp = row['timestamp']
            
            # CPU Alerts
            if row['cpu_percent'] >= cpu_critical:
                alerts.append({
                    'severity': 'critical',
                    'icon': '🔴',
                    'metric': 'CPU',
                    'device': device,
                    'value': row['cpu_percent'],
                    'threshold': cpu_critical,
                    'message': f"CPU usage at {row['cpu_percent']:.1f}% (Critical threshold: {cpu_critical}%)",
                    'timestamp': timestamp
                })
            elif row['cpu_percent'] >= cpu_warning:
                alerts.append({
                    'severity': 'warning',
                    'icon': '🟡',
                    'metric': 'CPU',
                    'device': device,
                    'value': row['cpu_percent'],
                    'threshold': cpu_warning,
                    'message': f"CPU usage at {row['cpu_percent']:.1f}% (Warning threshold: {cpu_warning}%)",
                    'timestamp': timestamp
                })
            
            # Memory Alerts
            if row['memory_percent'] >= mem_critical:
                alerts.append({
                    'severity': 'critical',
                    'icon': '🔴',
                    'metric': 'Memory',
                    'device': device,
                    'value': row['memory_percent'],
                    'threshold': mem_critical,
                    'message': f"Memory usage at {row['memory_percent']:.1f}% (Critical threshold: {mem_critical}%)",
                    'timestamp': timestamp
                })
            elif row['memory_percent'] >= mem_warning:
                alerts.append({
                    'severity': 'warning',
                    'icon': '🟡',
                    'metric': 'Memory',
                    'device': device,
                    'value': row['memory_percent'],
                    'threshold': mem_warning,
                    'message': f"Memory usage at {row['memory_percent']:.1f}% (Warning threshold: {mem_warning}%)",
                    'timestamp': timestamp
                })
            
            # Disk Alerts
            if row['disk_percent'] >= disk_critical:
                alerts.append({
                    'severity': 'critical',
                    'icon': '🔴',
                    'metric': 'Disk',
                    'device': device,
                    'value': row['disk_percent'],
                    'threshold': disk_critical,
                    'message': f"Disk usage at {row['disk_percent']:.1f}% (Critical threshold: {disk_critical}%)",
                    'timestamp': timestamp
                })
            elif row['disk_percent'] >= disk_warning:
                alerts.append({
                    'severity': 'warning',
                    'icon': '🟡',
                    'metric': 'Disk',
                    'device': device,
                    'value': row['disk_percent'],
                    'threshold': disk_warning,
                    'message': f"Disk usage at {row['disk_percent']:.1f}% (Warning threshold: {disk_warning}%)",
                    'timestamp': timestamp
                })
        
        # === ALERT SUMMARY ===
        critical_count = len([a for a in alerts if a['severity'] == 'critical'])
        warning_count = len([a for a in alerts if a['severity'] == 'warning'])
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🔴 Critical Alerts", critical_count)
        
        with col2:
            st.metric("🟡 Warning Alerts", warning_count)
        
        with col3:
            st.metric("✅ Total Devices", len(df))
        
        with col4:
            st.metric("📊 Healthy Devices", len(df) - len(set([a['device'] for a in alerts])))
        
        st.write("---")
        
        # === ACTIVE ALERTS ===
        if alerts:
            st.subheader(f"🚨 Active Alerts ({len(alerts)})")
            
            # Sort by severity
            alerts_sorted = sorted(alerts, key=lambda x: (0 if x['severity'] == 'critical' else 1, x['timestamp']), reverse=True)
            
            for alert in alerts_sorted:
                severity_color = {
                    'critical': '#ff4444',
                    'warning': '#ffaa00'
                }
                
                with st.container():
                    col_icon, col_content, col_action = st.columns([1, 10, 2])
                    
                    with col_icon:
                        st.markdown(f"<h1 style='text-align: center; margin: 0;'>{alert['icon']}</h1>", unsafe_allow_html=True)
                    
                    with col_content:
                        st.markdown(f"**{alert['device']}** - {alert['metric']} {alert['severity'].upper()}")
                        st.write(alert['message'])
                        
                        age = datetime.now() - alert['timestamp']
                        if age.total_seconds() < 60:
                            age_str = f"{int(age.total_seconds())}s ago"
                        elif age.total_seconds() < 3600:
                            age_str = f"{int(age.total_seconds() / 60)}m ago"
                        else:
                            age_str = f"{int(age.total_seconds() / 3600)}h ago"
                        
                        st.caption(f"🕐 {age_str} | {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    with col_action:
                        st.write("")
                        if st.button("✓ Ack", key=f"ack_{alert['device']}_{alert['metric']}"):
                            st.success("✓")
                
                st.write("---")
        
        else:
            st.success("✅ All Systems Operational")
            st.info("No alerts detected. All metrics are within configured thresholds.")
        
        st.write("---")
        
        # === DEVICE STATUS TABLE ===
        st.subheader("📊 Current Device Status")
        
        # Create status indicators
        def get_status(value, warning, critical):
            if value >= critical:
                return "🔴 Critical"
            elif value >= warning:
                return "🟡 Warning"
            else:
                return "✅ Normal"
        
        status_df = df.copy()
        status_df['CPU Status'] = status_df['cpu_percent'].apply(lambda x: get_status(x, cpu_warning, cpu_critical))
        status_df['Memory Status'] = status_df['memory_percent'].apply(lambda x: get_status(x, mem_warning, mem_critical))
        status_df['Disk Status'] = status_df['disk_percent'].apply(lambda x: get_status(x, disk_warning, disk_critical))
        
        # Format percentages
        status_df['CPU %'] = status_df['cpu_percent'].apply(lambda x: f"{x:.1f}%")
        status_df['Memory %'] = status_df['memory_percent'].apply(lambda x: f"{x:.1f}%")
        status_df['Disk %'] = status_df['disk_percent'].apply(lambda x: f"{x:.1f}%")
        
        # Select display columns
        display_cols = ['device_name', 'CPU %', 'CPU Status', 'Memory %', 'Memory Status', 'Disk %', 'Disk Status']
        
        st.dataframe(
            status_df[display_cols].rename(columns={'device_name': 'Device'}),
            use_container_width=True,
            height=300
        )
        
        st.write("---")
        
        # === ALERT HISTORY ===
        st.subheader("📜 Alert History (Last 24 Hours)")
        
        history_query = """
            SELECT 
                d.device_name,
                m.timestamp,
                m.cpu_percent,
                m.memory_percent,
                m.disk_percent
            FROM metrics m
            JOIN devices d ON m.device_id = d.device_id
            WHERE m.timestamp >= NOW() - INTERVAL '24 hours'
              AND (m.cpu_percent >= 70 OR m.memory_percent >= 75 OR m.disk_percent >= 80)
            ORDER BY m.timestamp DESC
            LIMIT 100
        """
        
        history_data = db.execute_query(history_query)
        
        if history_data:
            history_df = pd.DataFrame(history_data)
            
            st.write(f"Found {len(history_df)} threshold violations in the last 24 hours")
            
            if st.checkbox("Show detailed history"):
                history_df['timestamp'] = pd.to_datetime(history_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
                
                for col in ['cpu_percent', 'memory_percent', 'disk_percent']:
                    history_df[col] = history_df[col].astype(float).apply(lambda x: f"{x:.1f}%")
                
                st.dataframe(
                    history_df.rename(columns={
                        'device_name': 'Device',
                        'timestamp': 'Timestamp',
                        'cpu_percent': 'CPU',
                        'memory_percent': 'Memory',
                        'disk_percent': 'Disk'
                    }),
                    use_container_width=True,
                    height=400
                )
        else:
            st.info("No threshold violations in the last 24 hours")
        
        # Auto-refresh
        if auto_refresh:
            import time
            st.write("---")
            st.info("🔄 Auto-refreshing in 30 seconds...")
            time.sleep(30)
            st.rerun()
    
    else:
        st.warning("⚠️ No device metrics available")
        st.info("💡 Metrics will appear once your data collector starts sending data")

except Exception as e:
    st.error(f"❌ Error loading alert data: {e}")
    st.exception(e)
    st.info("💡 Make sure the database is running and metrics are being collected")

st.write("---")
st.caption("💡 Alerts are generated based on real-time metrics from your devices")
