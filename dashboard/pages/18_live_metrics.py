"""
Live Metrics Dashboard - Real-Time System Monitoring
"""

import sys
import time
from pathlib import Path
from datetime import datetime, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Ensure project root in sys.path
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Live Metrics", page_icon="📡", layout="wide")

from utils.session_handler import require_login  # noqa: E402
from utils.db_postgres import db  # noqa: E402


def safe_float(value, default=0.0):
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


require_login()

st.title("📡 Live Metrics Monitor")
st.write("Real-time visualization of your system metrics")
st.write("---")

refresh_interval = st.sidebar.slider("Refresh interval (seconds)", 10, 60, 30)

placeholder_metrics = st.empty()
placeholder_chart = st.empty()

while True:
    try:
        query = """
            SELECT
                d.device_name,
                m.cpu_percent,
                m.memory_percent,
                m.disk_percent,
                m.network_sent_mb,
                m.network_recv_mb,
                m."timestamp"
            FROM metrics m
            JOIN devices d ON m.device_id = d.device_id
            WHERE m."timestamp" >= NOW() - INTERVAL '10 minutes'
            ORDER BY m."timestamp" DESC;
        """
        rows = db.execute_query(query)
    except Exception as e:
        st.error(f"❌ Error loading metrics: {e}")
        break

    if not rows:
        placeholder_metrics.info("No recent metrics found (last 10 minutes).")
        time.sleep(refresh_interval)
        st.rerun()

    df = pd.DataFrame(rows)

    for col in ["cpu_percent", "memory_percent", "disk_percent",
                "network_sent_mb", "network_recv_mb"]:
        if col in df.columns:
            df[col] = df[col].apply(safe_float)

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    latest = df.iloc[0]

    with placeholder_metrics.container():
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("CPU (%)", safe_float(latest.get("cpu_percent")))
        with col2:
            st.metric("Memory (%)", safe_float(latest.get("memory_percent")))
        with col3:
            st.metric("Disk (%)", safe_float(latest.get("disk_percent")))
        with col4:
            st.metric("Network Sent (MB)", safe_float(latest.get("network_sent_mb")))

    cpu_fig = go.Figure()
    cpu_fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["cpu_percent"],
            mode="lines",
            name="CPU (%)",
        )
    )
    cpu_fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["memory_percent"],
            mode="lines",
            name="Memory (%)",
        )
    )
    cpu_fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Usage (%)",
        legend=dict(orientation="h"),
        height=350,
    )

    with placeholder_chart.container():
        st.plotly_chart(cpu_fig, use_container_width=True)

    time.sleep(refresh_interval)
    st.rerun()