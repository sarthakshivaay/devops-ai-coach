"""
Overview Dashboard - Real-Time Metrics from Your MacBook
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Ensure project root in sys.path
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Overview", page_icon="📊", layout="wide")

from utils.session_handler import require_login  # noqa: E402
from utils.db_postgres import db  # noqa: E402


def safe_float(value, default=0.0):
    """Convert value to float, handling None and bad strings."""
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


require_login()

st.title("📊 System Overview - Live Metrics")
st.write("---")
st.write("High-level view of CPU, memory, disk and network usage for your devices.")

# ---- Data loading ----

try:
    # Last 24 hours of metrics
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
        WHERE m."timestamp" >= NOW() - INTERVAL '24 hours'
        ORDER BY m."timestamp" DESC;
    """
    rows = db.execute_query(query)
except Exception as e:
    st.error(f"❌ Error loading metrics: {e}")
    st.stop()

if not rows:
    st.info("No metrics found in the last 24 hours.")
    st.stop()

df = pd.DataFrame(rows)

# Ensure numeric columns have no None values
for col in ["cpu_percent", "memory_percent", "disk_percent",
            "network_sent_mb", "network_recv_mb"]:
    if col in df.columns:
        df[col] = df[col].apply(safe_float)

# Convert timestamp
if "timestamp" in df.columns:
    df["timestamp"] = pd.to_datetime(df["timestamp"])

# ---- Summary metrics ----

latest = df.iloc[0]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("CPU (%)", safe_float(latest.get("cpu_percent")))
with col2:
    st.metric("Memory (%)", safe_float(latest.get("memory_percent")))
with col3:
    st.metric("Disk (%)", safe_float(latest.get("disk_percent")))
with col4:
    st.metric("Network Sent (MB)", safe_float(latest.get("network_sent_mb")))

# ---- Time-series charts ----

st.subheader("📈 CPU & Memory over time")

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
        yaxis="y2",
    )
)
cpu_fig.update_layout(
    xaxis_title="Time",
    yaxis_title="CPU (%)",
    yaxis2=dict(title="Memory (%)", overlaying="y", side="right"),
    legend=dict(orientation="h"),
    height=400,
)

st.plotly_chart(cpu_fig, use_container_width=True)

st.subheader("💾 Disk & Network over time")

disk_fig = go.Figure()
disk_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["disk_percent"],
        mode="lines",
        name="Disk (%)",
    )
)
disk_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["network_sent_mb"],
        mode="lines",
        name="Network Sent (MB)",
        yaxis="y2",
    )
)
disk_fig.add_trace(
    go.Scatter(
        x=df["timestamp"],
        y=df["network_recv_mb"],
        mode="lines",
        name="Network Received (MB)",
        yaxis="y2",
    )
)
disk_fig.update_layout(
    xaxis_title="Time",
    yaxis_title="Disk (%)",
    yaxis2=dict(title="Network (MB)", overlaying="y", side="right"),
    legend=dict(orientation="h"),
    height=400,
)

st.plotly_chart(disk_fig, use_container_width=True)