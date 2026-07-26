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

st.set_page_config(page_title="Overview", layout="wide")
st.title("📊 System Overview")

conn = get_connection()

# Key metrics
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("🖥️ Devices", pd.read_sql_query("SELECT COUNT(*) as c FROM devices", conn)["c"].iloc[0])
col2.metric("📈 Metrics", f"{pd.read_sql_query('SELECT COUNT(*) as c FROM system_metrics', conn)['c'].iloc[0]:,}")
col3.metric("⚠️ Anomalies", pd.read_sql_query("SELECT COUNT(*) as c FROM anomalies", conn)["c"].iloc[0])
col4.metric("💰 Cost", pd.read_sql_query("SELECT COUNT(*) as c FROM cost_analysis", conn)["c"].iloc[0])
col5.metric("⭐ Scores", pd.read_sql_query("SELECT COUNT(*) as c FROM performance_scores", conn)["c"].iloc[0])

st.divider()

# Latest performance
st.subheader("🤖 Latest Performance Grade")
latest_score = pd.read_sql_query(
    "SELECT overall_score, cpu_score, memory_score, disk_score, grade FROM performance_scores ORDER BY timestamp DESC LIMIT 1",
    conn
)

if not latest_score.empty:
    score = latest_score.iloc[0]
    grade = score['grade']
    overall = score['overall_score']
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Grade", grade)
    col2.metric("Overall Score", f"{overall:.1f}/100")
    col3.metric("CPU", f"{score['cpu_score']:.1f}")
    col4.metric("Memory", f"{score['memory_score']:.1f}")
else:
    st.info("No performance scores yet")

st.divider()

# Critical issues
st.subheader("🚨 Critical Anomalies")
critical = pd.read_sql_query(
    "SELECT timestamp, device_name, anomaly_type, severity, value, threshold FROM anomalies WHERE severity='critical' ORDER BY timestamp DESC LIMIT 5",
    conn
)

if not critical.empty:
    st.dataframe(critical, use_container_width=True, hide_index=True)
else:
    st.success("✅ No critical anomalies")

st.divider()

# Recommendations
st.subheader("💡 AI Recommendations")
recs = pd.read_sql_query(
    "SELECT DISTINCT recommendations FROM performance_scores WHERE recommendations IS NOT NULL ORDER BY timestamp DESC LIMIT 3",
    conn
)

if not recs.empty:
    for idx, rec in recs.iterrows():
        st.info(f"🎯 {rec['recommendations']}")
else:
    st.write("No recommendations available")
