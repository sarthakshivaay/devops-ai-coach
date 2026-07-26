import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.db_postgres import db
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")
render_user_header()

if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

st.title("📊 System Analytics & Insights")
st.markdown("Advanced analytics across all monitored devices")

# Time range selector
col1, col2 = st.columns([3, 1])
with col1:
    time_range = st.selectbox(
        "Time Range",
        ["Last Hour", "Last 6 Hours", "Last 24 Hours", "Last 7 Days", "Last 30 Days"],
        index=2
    )

time_map = {
    "Last Hour": "1 hour",
    "Last 6 Hours": "6 hours",
    "Last 24 Hours": "24 hours",
    "Last 7 Days": "7 days",
    "Last 30 Days": "30 days"
}
interval = time_map[time_range]

with col2:
    auto_refresh = st.checkbox("Auto-refresh", value=False)
    if auto_refresh:
        import time
        time.sleep(10)
        st.rerun()

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. ALERT TRENDS OVER TIME
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("🚨 Alert Trends Over Time")

alert_trends_query = f"""
SELECT 
    DATE_TRUNC('hour', detected_at) as hour,
    severity,
    COUNT(*) as alert_count
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
GROUP BY DATE_TRUNC('hour', detected_at), severity
ORDER BY hour
"""

alert_trends = db.execute_query(alert_trends_query)

if alert_trends:
    df_trends = pd.DataFrame(alert_trends)
    df_trends['hour'] = pd.to_datetime(df_trends['hour'])
    
    df_pivot = df_trends.pivot_table(
        index='hour',
        columns='severity',
        values='alert_count',
        fill_value=0
    ).reset_index()
    
    fig_trends = go.Figure()
    
    colors = {
        'critical': '#FF4B4B',
        'warning': '#FFA500',
        'info': '#4ECDC4'
    }
    
    for severity in ['critical', 'warning', 'info']:
        if severity in df_pivot.columns:
            fig_trends.add_trace(go.Bar(
                name=severity.capitalize(),
                x=df_pivot['hour'],
                y=df_pivot[severity],
                marker_color=colors.get(severity, '#999')
            ))
    
    fig_trends.update_layout(
        barmode='stack',
        xaxis_title="Time",
        yaxis_title="Number of Alerts",
        height=350,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_trends, use_container_width=True)
else:
    st.info(f"No alerts in the {time_range.lower()}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. ALERT STATISTICS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📈 Alert Statistics")

stats_query = f"""
SELECT 
    COUNT(*) as total_alerts,
    COUNT(*) FILTER (WHERE severity = 'critical') as critical_count,
    COUNT(*) FILTER (WHERE severity = 'warning') as warning_count,
    COUNT(*) FILTER (WHERE severity = 'info') as info_count,
    COUNT(*) FILTER (WHERE status = 'acknowledged') as acknowledged_count,
    COUNT(*) FILTER (WHERE status = 'resolved') as resolved_count,
    COUNT(*) FILTER (WHERE status = 'active') as active_count
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
"""

stats = db.execute_query(stats_query)

if stats and stats[0]['total_alerts'] > 0:
    s = stats[0]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Alerts", s['total_alerts'])
        st.metric("🔴 Critical", s['critical_count'])
    
    with col2:
        st.metric("🟡 Warnings", s['warning_count'])
        st.metric("🔵 Info", s['info_count'])
    
    with col3:
        st.metric("⏳ Active", s['active_count'])
        st.metric("✅ Resolved", s['resolved_count'])
    
    with col4:
        resolution_rate = (s['resolved_count'] / s['total_alerts'] * 100) if s['total_alerts'] > 0 else 0
        st.metric("Resolution Rate", f"{resolution_rate:.1f}%")
        st.metric("👀 Acknowledged", s['acknowledged_count'])
else:
    st.info(f"No alerts in the {time_range.lower()}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. MEAN TIME TO RESOLVE (MTTR)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("⏱️ Mean Time To Resolve (MTTR)")

mttr_query = f"""
SELECT 
    AVG(EXTRACT(EPOCH FROM (resolved_at - detected_at))/60) as avg_resolution_minutes,
    MIN(EXTRACT(EPOCH FROM (resolved_at - detected_at))/60) as min_resolution_minutes,
    MAX(EXTRACT(EPOCH FROM (resolved_at - detected_at))/60) as max_resolution_minutes,
    COUNT(*) as resolved_count
FROM alerts
WHERE status = 'resolved'
AND detected_at >= NOW() - INTERVAL '{interval}'
AND resolved_at IS NOT NULL
"""

mttr = db.execute_query(mttr_query)

if mttr and mttr[0]['resolved_count'] and mttr[0]['resolved_count'] > 0:
    m = mttr[0]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_min = m['avg_resolution_minutes'] or 0
        st.metric("Average MTTR", f"{avg_min:.1f} min")
    
    with col2:
        min_min = m['min_resolution_minutes'] or 0
        st.metric("Fastest Resolution", f"{min_min:.1f} min")
    
    with col3:
        max_min = m['max_resolution_minutes'] or 0
        st.metric("Slowest Resolution", f"{max_min:.1f} min")
    
    with col4:
        st.metric("Resolved Alerts", m['resolved_count'])
else:
    st.info("No resolved alerts in this time range to calculate MTTR")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4. ALERT BREAKDOWN BY TYPE & SOURCE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📊 Alert Breakdown")

breakdown_query = f"""
SELECT 
    metric_type,
    source,
    severity,
    COUNT(*) as alert_count
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
GROUP BY metric_type, source, severity
ORDER BY alert_count DESC
"""

breakdown = db.execute_query(breakdown_query)

if breakdown:
    df_breakdown = pd.DataFrame(breakdown)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # By metric type
        df_metric = df_breakdown.groupby('metric_type')['alert_count'].sum().reset_index()
        df_metric = df_metric.sort_values('alert_count', ascending=False)
        
        fig_metric = px.pie(
            df_metric,
            values='alert_count',
            names='metric_type',
            title="Alerts by Metric Type",
            hole=0.4
        )
        fig_metric.update_layout(height=300)
        st.plotly_chart(fig_metric, use_container_width=True)
    
    with col2:
        # By severity
        df_severity = df_breakdown.groupby('severity')['alert_count'].sum().reset_index()
        
        fig_severity = px.pie(
            df_severity,
            values='alert_count',
            names='severity',
            title="Alerts by Severity",
            color='severity',
            color_discrete_map={'critical': '#FF4B4B', 'warning': '#FFA500', 'info': '#4ECDC4'},
            hole=0.4
        )
        fig_severity.update_layout(height=300)
        st.plotly_chart(fig_severity, use_container_width=True)
else:
    st.info("No alert breakdown data available")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 5. METRICS PERFORMANCE OVERVIEW
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("🖥️ System Performance Overview")

metrics_query = f"""
SELECT 
    d.device_name,
    AVG(m.cpu_percent) as avg_cpu,
    AVG(m.memory_percent) as avg_memory,
    AVG(m.disk_percent) as avg_disk,
    MAX(m.cpu_percent) as max_cpu,
    MAX(m.memory_percent) as max_memory,
    COUNT(m.metric_id) as data_points
FROM devices d
LEFT JOIN metrics m ON d.device_id = m.device_id 
    AND m.timestamp >= NOW() - INTERVAL '{interval}'
WHERE d.is_active = TRUE
GROUP BY d.device_name
ORDER BY d.device_name
"""

metrics_overview = db.execute_query(metrics_query)

if metrics_overview:
    df_metrics = pd.DataFrame([{
        'Device': row['device_name'],
        'Avg CPU %': float(row['avg_cpu'] or 0),
        'Avg Memory %': float(row['avg_memory'] or 0),
        'Avg Disk %': float(row['avg_disk'] or 0),
        'Max CPU %': float(row['max_cpu'] or 0),
        'Max Memory %': float(row['max_memory'] or 0),
        'Data Points': row['data_points'] or 0
    } for row in metrics_overview])
    
    tab1, tab2 = st.tabs(["Average Usage", "Peak Usage"])
    
    with tab1:
        fig_avg = go.Figure()
        fig_avg.add_trace(go.Bar(name='CPU', x=df_metrics['Device'], y=df_metrics['Avg CPU %'], marker_color='#FF6B6B'))
        fig_avg.add_trace(go.Bar(name='Memory', x=df_metrics['Device'], y=df_metrics['Avg Memory %'], marker_color='#4ECDC4'))
        fig_avg.add_trace(go.Bar(name='Disk', x=df_metrics['Device'], y=df_metrics['Avg Disk %'], marker_color='#95E1D3'))
        fig_avg.update_layout(
            title="Average Resource Usage by Device",
            barmode='group',
            yaxis_title="Usage %",
            height=350
        )
        st.plotly_chart(fig_avg, use_container_width=True)
    
    with tab2:
        fig_max = go.Figure()
        fig_max.add_trace(go.Bar(name='Max CPU', x=df_metrics['Device'], y=df_metrics['Max CPU %'], marker_color='red'))
        fig_max.add_trace(go.Bar(name='Max Memory', x=df_metrics['Device'], y=df_metrics['Max Memory %'], marker_color='orange'))
        fig_max.update_layout(
            title="Peak Resource Usage by Device",
            barmode='group',
            yaxis_title="Usage %",
            height=350
        )
        st.plotly_chart(fig_max, use_container_width=True)
else:
    st.info("No metrics data available")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 6. PEAK HOURS HEATMAP
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("🔥 Peak Alert Hours Heatmap")

heatmap_query = f"""
SELECT 
    EXTRACT(DOW FROM detected_at) as day_of_week,
    EXTRACT(HOUR FROM detected_at) as hour_of_day,
    COUNT(*) as alert_count
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
GROUP BY day_of_week, hour_of_day
ORDER BY day_of_week, hour_of_day
"""

heatmap_data = db.execute_query(heatmap_query)

if heatmap_data and len(heatmap_data) > 0:
    df_heatmap = pd.DataFrame(heatmap_data)
    df_heatmap['day_of_week'] = df_heatmap['day_of_week'].astype(int)
    df_heatmap['hour_of_day'] = df_heatmap['hour_of_day'].astype(int)
    
    pivot_heatmap = df_heatmap.pivot_table(
        index='day_of_week',
        columns='hour_of_day',
        values='alert_count',
        fill_value=0
    )
    
    day_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    pivot_heatmap.index = [day_names[int(i)] for i in pivot_heatmap.index]
    
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=pivot_heatmap.values,
        x=pivot_heatmap.columns,
        y=pivot_heatmap.index,
        colorscale='Reds',
        hoverongaps=False
    ))
    
    fig_heatmap.update_layout(
        title="Alert Frequency by Day and Hour",
        xaxis_title="Hour of Day",
        yaxis_title="Day of Week",
        height=400
    )
    
    st.plotly_chart(fig_heatmap, use_container_width=True)
else:
    st.info("Not enough data for heatmap")

st.divider()
st.caption(f"Analytics for {time_range.lower()} • Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
