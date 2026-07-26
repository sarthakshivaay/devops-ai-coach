from auth.decorators import login_required, get_current_user
import streamlit as st

login_required()
user = get_current_user()

# --- ORIGINAL CONTENT BELOW ---
import streamlit as st
import pandas as pd
import sqlite3

DB_PATH = "/Users/sarthaktyagi/devops-ai-coach-mac/data/metrics_mac.db"

@st.cache_resource
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

st.set_page_config(page_title="Anomalies", layout="wide")
st.title("⚠️ Anomaly Detection")

conn = get_connection()

anomalies_df = pd.read_sql_query(
    "SELECT timestamp, device_name, anomaly_type, severity, value, threshold, description FROM anomalies ORDER BY timestamp DESC",
    conn
)

if not anomalies_df.empty:
    st.metric("Total Anomalies", len(anomalies_df))
    
    severity_filter = st.multiselect(
        "Filter by Severity",
        ["critical", "high", "medium", "low"],
        default=["critical", "high"]
    )
    
    filtered = anomalies_df[anomalies_df["severity"].str.lower().isin(severity_filter)]
    
    if not filtered.empty:
        st.divider()
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🔴 Critical", len(filtered[filtered["severity"].str.lower() == "critical"]))
        col2.metric("🟠 High", len(filtered[filtered["severity"].str.lower() == "high"]))
        col3.metric("🟡 Medium", len(filtered[filtered["severity"].str.lower() == "medium"]))
        col4.metric("🟢 Low", len(filtered[filtered["severity"].str.lower() == "low"]))
        
        st.divider()
        st.subheader("Anomaly Details")
        st.dataframe(filtered, use_container_width=True, hide_index=True)
    else:
        st.info("No anomalies in selected range")
else:
    st.success("✅ No anomalies detected")
