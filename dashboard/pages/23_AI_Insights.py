"""
AI Insights & Predictions - Groq-powered copilot
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.session_handler import require_login
from utils.db_postgres import db
from utils.config import GROQ_API_KEY
from utils.groq_analyzer import groq_analyzer

st.set_page_config(page_title="AI Insights", page_icon="🤖", layout="wide")

require_login()

st.title("🤖 AI Insights & Predictions")
st.caption("Enterprise AI copilot: reads your metrics, anomalies, and alerts to explain what is happening and what to do next.")

if not GROQ_API_KEY or not groq_analyzer.is_available():
    st.warning("⚠️ Groq API not configured or client not available. Set GROQ_API_KEY in .env and restart the app.")
    st.stop()

# ========== CONTROL BAR ==========
col1, col2, col3 = st.columns(3)

with col1:
    time_range = st.selectbox(
        "Time range",
        ["Last 1 hour", "Last 6 hours", "Last 24 hours"],
        index=1,
    )

hours_map = {"Last 1 hour": 1, "Last 6 hours": 6, "Last 24 hours": 24}
hours = hours_map[time_range]

with col2:
    include_anomalies = st.checkbox("Include anomalies", value=True)

with col3:
    include_alerts = st.checkbox("Include alerts", value=True)

st.write("---")

def fetch_recent_anomalies(hours: int) -> pd.DataFrame:
    try:
        metrics_query = """
            SELECT 
                m.metric_id,
                m.timestamp,
                d.device_name,
                m.cpu_percent,
                m.memory_percent,
                m.disk_percent,
                m.network_sent_mb,
                m.network_recv_mb
            FROM metrics m
            JOIN devices d ON m.device_id = d.device_id
            WHERE m.timestamp >= NOW() - INTERVAL %s
            ORDER BY m.timestamp DESC
            LIMIT 2000
        """
        rows = db.execute_query(metrics_query, (f"{hours} hours",))
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        for col in ["cpu_percent", "memory_percent", "disk_percent", "network_sent_mb", "network_recv_mb"]:
            df[col] = df[col].astype(float)

        numeric = ["cpu_percent", "memory_percent", "disk_percent", "network_sent_mb", "network_recv_mb"]
        for col in numeric:
            mean = df[col].mean()
            std = df[col].std() or 1.0
            df[f"{col}_anomaly"] = df[col] > mean + 2 * std

        df["is_anomaly"] = (
            df["cpu_percent_anomaly"]
            | df["memory_percent_anomaly"]
            | df["disk_percent_anomaly"]
            | df["network_sent_mb_anomaly"]
            | df["network_recv_mb_anomaly"]
        )
        return df[df["is_anomaly"]].copy()
    except Exception as e:
        st.error(f"Error loading anomalies context: {e}")
        return pd.DataFrame()

def fetch_recent_alerts(hours: int) -> pd.DataFrame:
    try:
        metrics_query = """
            SELECT 
                d.device_name,
                m.timestamp,
                m.cpu_percent,
                m.memory_percent,
                m.disk_percent
            FROM devices d
            LEFT JOIN metrics m ON d.device_id = m.device_id
            WHERE m.timestamp >= NOW() - INTERVAL %s
            ORDER BY m.timestamp DESC
        """
        rows = db.execute_query(metrics_query, (f"{hours} hours",))
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        for col in ["cpu_percent", "memory_percent", "disk_percent"]:
            df[col] = df[col].astype(float)
        return df
    except Exception as e:
        st.error(f"Error loading alerts context: {e}")
        return pd.DataFrame()

with st.spinner("Collecting recent anomalies and alerts..."):
    anomalies_df = fetch_recent_anomalies(hours) if include_anomalies else pd.DataFrame()
    alerts_df = fetch_recent_alerts(hours) if include_alerts else pd.DataFrame()

col_a, col_b = st.columns(2)
with col_a:
    st.metric("Detected anomalies (sample)", len(anomalies_df))
with col_b:
    st.metric("Metric snapshots for alerts", len(alerts_df))

st.write("---")

def build_context(anom_df: pd.DataFrame, alert_df: pd.DataFrame, hours: int) -> str:
    parts = [f"Time window: last {hours} hours."]

    if not anom_df.empty:
        sample = anom_df.head(50)
        parts.append("Recent anomalies (up to 50 rows):")
        for _, row in sample.iterrows():
            parts.append(
                f"[{row['timestamp']}] device={row['device_name']}, "
                f"cpu={row['cpu_percent']:.1f}%, mem={row['memory_percent']:.1f}%, "
                f"disk={row['disk_percent']:.1f}%, net_sent={row['network_sent_mb']:.1f}MB, "
                f"net_recv={row['network_recv_mb']:.1f}MB"
            )
    else:
        parts.append("No anomalies detected in this window.")

    if not alert_df.empty:
        sample = alert_df.head(50)
        parts.append("Recent metric snapshots for alerts (up to 50 rows):")
        for _, row in sample.iterrows():
            parts.append(
                f"[{row['timestamp']}] device={row['device_name']}, "
                f"cpu={row['cpu_percent']:.1f}%, mem={row['memory_percent']:.1f}%, "
                f"disk={row['disk_percent']:.1f}%"
            )
    else:
        parts.append("Metrics are present but no explicit alert summary constructed.")

    return "\n".join(parts)

context_text = build_context(anomalies_df, alerts_df, hours)

st.subheader("🧠 AI Insight")
st.markdown("Click the button below to analyze the current state of your infrastructure.")

if st.button("🔍 Generate AI Insight", type="primary"):
    with st.spinner("Calling AI copilot (Groq)..."):
        question = (
            "Summarize what is happening in the infrastructure, "
            "identify main risks and likely root causes, and provide "
            "prioritized remediation actions based on the context."
        )
        result = groq_analyzer.chat(question=question, context=context_text)

        if result.get("status") != "success":
            st.error(f"AI error: {result.get('message')}")
        else:
            answer = result.get("answer", "")

            # Show as a single markdown block (model already structures answer)
            st.markdown(answer)

        with st.expander("🔎 Technical context sent to AI"):
            st.text(context_text)
