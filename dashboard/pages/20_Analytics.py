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
from utils.session_handler import require_login, get_current_user

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")
render_user_header()

# Require login
require_login()

st.title("📊 System Analytics & Insights")
st.markdown("Advanced analytics across all monitored devices.")
st.write("---")

# Time range selector
col1, col2 = st.columns([3, 1])
with col1:
    time_range = st.selectbox(
        "Time Range",
        ["Last Hour", "Last 6 Hours", "Last 24 Hours", "Last 7 Days", "Last 30 Days"],
        index=2,
    )

time_map = {
    "Last Hour": "1 hour",
    "Last 6 Hours": "6 hours",
    "Last 24 Hours": "24 hours",
    "Last 7 Days": "7 days",
    "Last 30 Days": "30 days",
}
interval = time_map[time_range]

with col2:
    auto_refresh = st.checkbox("Auto-refresh", value=False)
    if auto_refresh:
        import time as _time
        _time.sleep(10)
        st.rerun()

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. ALERT TRENDS OVER TIME
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("🚨 Alert Trends Over Time")

alert_trends_query = f"""
SELECT 
    DATE_TRUNC('hour', detected_at) AS hour,
    severity,
    COUNT(*) AS alert_count
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
GROUP BY DATE_TRUNC('hour', detected_at), severity
ORDER BY hour
"""

alert_trends = db.execute_query(alert_trends_query)

if alert_trends:
    df_trends = pd.DataFrame(alert_trends)
    df_trends["hour"] = pd.to_datetime(df_trends["hour"])

    df_pivot = (
        df_trends.pivot_table(
            index="hour",
            columns="severity",
            values="alert_count",
            fill_value=0,
        )
        .reset_index()
        .sort_values("hour")
    )

    fig_trends = go.Figure()

    colors = {
        "critical": "#FF4B4B",
        "warning": "#FFA500",
        "info": "#4ECDC4",
    }

    for severity in ["critical", "warning", "info"]:
        if severity in df_pivot.columns:
            fig_trends.add_trace(
                go.Bar(
                    name=severity.capitalize(),
                    x=df_pivot["hour"],
                    y=df_pivot[severity],
                    marker_color=colors.get(severity, "#999"),
                )
            )

    fig_trends.update_layout(
        barmode="stack",
        xaxis_title="Time",
        yaxis_title="Number of Alerts",
        height=350,
        hovermode="x unified",
    )

    st.plotly_chart(fig_trends, use_container_width=True)
else:
    st.info(f"No alerts in the {time_range.lower()}.")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. ALERT STATISTICS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📈 Alert Statistics")

stats_query = f"""
SELECT 
    COUNT(*) AS total_alerts,
    COUNT(*) FILTER (WHERE severity = 'critical') AS critical_count,
    COUNT(*) FILTER (WHERE severity = 'warning') AS warning_count,
    COUNT(*) FILTER (WHERE severity = 'info') AS info_count,
    COUNT(*) FILTER (WHERE status = 'acknowledged') AS acknowledged_count,
    COUNT(*) FILTER (WHERE status = 'resolved') AS resolved_count,
    COUNT(*) FILTER (WHERE status = 'active') AS active_count
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
"""

stats = db.execute_query(stats_query)

if stats and stats[0]["total_alerts"] > 0:
    s = stats[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Alerts", s["total_alerts"])
        st.metric("🔴 Critical", s["critical_count"])

    with col2:
        st.metric("🟡 Warnings", s["warning_count"])
        st.metric("🔵 Info", s["info_count"])

    with col3:
        st.metric("⏳ Active", s["active_count"])
        st.metric("✅ Resolved", s["resolved_count"])

    with col4:
        resolution_rate = (
            s["resolved_count"] / s["total_alerts"] * 100
            if s["total_alerts"] > 0
            else 0
        )
        st.metric("Resolution Rate", f"{resolution_rate:.1f}%")
        st.metric("👀 Acknowledged", s["acknowledged_count"])
else:
    st.info(f"No alerts in the {time_range.lower()} to compute statistics.")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. MEAN TIME TO RESOLVE (MTTR)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("⏱️ Mean Time To Resolve (MTTR)")

mttr_query = f"""
SELECT 
    AVG(EXTRACT(EPOCH FROM (resolved_at - detected_at))/60) AS avg_resolution_minutes,
    MIN(EXTRACT(EPOCH FROM (resolved_at - detected_at))/60) AS min_resolution_minutes,
    MAX(EXTRACT(EPOCH FROM (resolved_at - detected_at))/60) AS max_resolution_minutes,
    COUNT(*) AS resolved_count
FROM alerts
WHERE status = 'resolved'
  AND detected_at >= NOW() - INTERVAL '{interval}'
  AND resolved_at IS NOT NULL
"""

mttr = db.execute_query(mttr_query)

if mttr and mttr[0]["resolved_count"] and mttr[0]["resolved_count"] > 0:
    m = mttr[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        avg_min = m["avg_resolution_minutes"] or 0
        st.metric("Average MTTR", f"{avg_min:.1f} min")

    with col2:
        min_min = m["min_resolution_minutes"] or 0
        st.metric("Fastest Resolution", f"{min_min:.1f} min")

    with col3:
        max_min = m["max_resolution_minutes"] or 0
        st.metric("Slowest Resolution", f"{max_min:.1f} min")

    with col4:
        st.metric("Resolved Alerts", m["resolved_count"])
else:
    st.info("No resolved alerts in this time range to calculate MTTR.")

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
    COUNT(*) AS alert_count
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
        df_metric = (
            df_breakdown.groupby("metric_type")["alert_count"]
            .sum()
            .reset_index()
            .sort_values("alert_count", ascending=False)
        )

        fig_metric = px.pie(
            df_metric,
            values="alert_count",
            names="metric_type",
            title="Alerts by Metric Type",
            hole=0.4,
        )
        fig_metric.update_layout(height=300)
        st.plotly_chart(fig_metric, use_container_width=True)

    with col2:
        # By severity
        df_severity = (
            df_breakdown.groupby("severity")["alert_count"]
            .sum()
            .reset_index()
        )

        fig_severity = px.pie(
            df_severity,
            values="alert_count",
            names="severity",
            title="Alerts by Severity",
            color="severity",
            color_discrete_map={
                "critical": "#FF4B4B",
                "warning": "#FFA500",
                "info": "#4ECDC4",
            },
            hole=0.4,
        )
        fig_severity.update_layout(height=300)
        st.plotly_chart(fig_severity, use_container_width=True)
else:
    st.info(f"No alerts in the {time_range.lower()} to build breakdowns.")

st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
