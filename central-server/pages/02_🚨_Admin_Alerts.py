import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

st.set_page_config(
    page_title="Admin Alerts Dashboard",
    page_icon="🚨",
    layout="wide"
)

# ============================================================
# CONFIGURATION
# ============================================================

API_BASE_URL = "http://localhost:8000"
AUTO_REFRESH_INTERVAL = 10  # seconds

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def fetch_alert_stats():
    """Fetch alert statistics from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/alerts/stats", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to fetch stats: {e}")
        return None

def fetch_alerts(severity=None, device_name=None, limit=50, offset=0):
    """Fetch alerts with filters from API"""
    try:
        params = {
            "limit": limit,
            "offset": offset
        }
        if severity and severity != "All":
            params["severity"] = severity.lower()
        if device_name:
            params["device_name"] = device_name
            
        response = requests.get(f"{API_BASE_URL}/api/alerts", params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to fetch alerts: {e}")
        return None

def format_timestamp(ts):
    """Format timestamp for display"""
    try:
        dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return ts

def get_severity_color(severity):
    """Get color for severity badge"""
    colors = {
        "critical": "#ff4b4b",
        "warning": "#ffa500",
        "info": "#4b9eff"
    }
    return colors.get(severity.lower(), "#666")

# ============================================================
# MAIN DASHBOARD
# ============================================================

st.title("🚨 Admin Alerts Dashboard")
st.markdown("Real-time monitoring of system alerts and anomalies")

# Auto-refresh toggle
col1, col2 = st.columns([3, 1])
with col2:
    auto_refresh = st.checkbox("Auto-refresh (10s)", value=True)

# Create placeholder for auto-updating content
dashboard_placeholder = st.empty()

# Refresh loop
refresh_count = 0
while True:
    with dashboard_placeholder.container():
        
        # ============================================================
        # STATS SECTION
        # ============================================================
        
        stats = fetch_alert_stats()
        
        if stats:
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.metric(
                    label="Total Alerts",
                    value=stats["total_alerts"],
                    delta=f"+{stats['last_hour']} last hour"
                )
            
            with col2:
                st.metric(
                    label="🔴 Critical",
                    value=stats["critical"],
                    delta="High Priority"
                )
            
            with col3:
                st.metric(
                    label="🟡 Warnings",
                    value=stats["warning"],
                    delta="Medium Priority"
                )
            
            with col4:
                st.metric(
                    label="🔵 Info",
                    value=stats["info"],
                    delta="Low Priority"
                )
            
            with col5:
                st.metric(
                    label="Last 24h",
                    value=stats["last_24h"],
                    delta="Recent Activity"
                )
        
        st.divider()
        
        # ============================================================
        # FILTERS SECTION
        # ============================================================
        
        st.subheader("🔍 Filter Alerts")
        
        filter_col1, filter_col2, filter_col3 = st.columns([2, 2, 1])
        
        with filter_col1:
            severity_filter = st.selectbox(
                "Severity",
                options=["All", "Critical", "Warning", "Info"],
                key=f"severity_{refresh_count}"
            )
        
        with filter_col2:
            device_filter = st.text_input(
                "Device Name",
                placeholder="e.g., Sarthak's MacBook Air",
                key=f"device_{refresh_count}"
            )
        
        with filter_col3:
            limit = st.number_input(
                "Show Records",
                min_value=10,
                max_value=200,
                value=50,
                step=10,
                key=f"limit_{refresh_count}"
            )
        
        # ============================================================
        # ALERTS TABLE
        # ============================================================
        
        st.subheader("📋 Recent Alerts")
        
        alerts_data = fetch_alerts(
            severity=severity_filter,
            device_name=device_filter if device_filter else None,
            limit=limit
        )
        
        if alerts_data and alerts_data["alerts"]:
            df = pd.DataFrame(alerts_data["alerts"])
            
            # Format columns
            if not df.empty:
                df["timestamp"] = df["timestamp"].apply(format_timestamp)
                
                # Create severity badge with color
                def severity_badge(severity):
                    color = get_severity_color(severity)
                    return f':{severity.lower()}[{severity.upper()}]'
                
                # Display table with enhanced formatting
                st.dataframe(
                    df[["timestamp", "device_name", "severity", "alert_type", "message", "metric_value"]],
                    use_container_width=True,
                    height=400,
                    column_config={
                        "timestamp": st.column_config.TextColumn("Timestamp", width="medium"),
                        "device_name": st.column_config.TextColumn("Device", width="medium"),
                        "severity": st.column_config.TextColumn("Severity", width="small"),
                        "alert_type": st.column_config.TextColumn("Type", width="medium"),
                        "message": st.column_config.TextColumn("Message", width="large"),
                        "metric_value": st.column_config.NumberColumn("Value", format="%.2f"),
                    }
                )
                
                # Pagination info
                st.caption(f"Showing {len(df)} of {alerts_data['total_count']} alerts")
                
                # ============================================================
                # VISUALIZATIONS
                # ============================================================
                
                st.divider()
                st.subheader("📊 Alert Analytics")
                
                viz_col1, viz_col2 = st.columns(2)
                
                with viz_col1:
                    # Alerts by severity pie chart
                    severity_counts = df["severity"].value_counts()
                    fig_severity = px.pie(
                        values=severity_counts.values,
                        names=severity_counts.index,
                        title="Alerts by Severity",
                        color=severity_counts.index,
                        color_discrete_map={
                            "critical": "#ff4b4b",
                            "warning": "#ffa500",
                            "info": "#4b9eff"
                        }
                    )
                    st.plotly_chart(fig_severity, use_container_width=True)
                
                with viz_col2:
                    # Alerts by type bar chart
                    type_counts = df["alert_type"].value_counts().head(10)
                    fig_types = px.bar(
                        x=type_counts.values,
                        y=type_counts.index,
                        orientation='h',
                        title="Top Alert Types",
                        labels={"x": "Count", "y": "Alert Type"}
                    )
                    st.plotly_chart(fig_types, use_container_width=True)
                
                # Timeline chart
                if "timestamp" in df.columns:
                    st.subheader("📈 Alert Timeline")
                    df_timeline = df.copy()
                    df_timeline["timestamp"] = pd.to_datetime(df_timeline["timestamp"])
                    df_timeline = df_timeline.set_index("timestamp").resample("5min").size().reset_index(name="count")
                    
                    fig_timeline = px.line(
                        df_timeline,
                        x="timestamp",
                        y="count",
                        title="Alerts Over Time (5-minute intervals)",
                        labels={"count": "Number of Alerts", "timestamp": "Time"}
                    )
                    st.plotly_chart(fig_timeline, use_container_width=True)
        
        else:
            st.info("No alerts found with the selected filters.")
        
        # ============================================================
        # FOOTER
        # ============================================================
        
        st.divider()
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.caption(f"Last updated: {current_time} | Refresh #{refresh_count + 1}")
    
    # Auto-refresh control
    if not auto_refresh:
        break
    
    time.sleep(AUTO_REFRESH_INTERVAL)
    refresh_count += 1
    st.rerun()
