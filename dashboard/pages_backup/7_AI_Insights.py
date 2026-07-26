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

st.set_page_config(page_title="AI Insights", layout="wide")
st.title("🤖 AI Insights & Predictions")

conn = get_connection()

# ============================================================================
# PERFORMANCE SCORES
# ============================================================================
st.subheader("⭐ Performance Scores")

scores = pd.read_sql_query(
    "SELECT timestamp, device_name, overall_score, cpu_score, memory_score, disk_score, network_score, stability_score, grade, recommendations FROM performance_scores ORDER BY timestamp DESC LIMIT 20",
    conn
)

if not scores.empty:
    latest = scores.iloc[0]
    
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Grade", latest['grade'])
    col2.metric("Overall", f"{latest['overall_score']:.1f}")
    col3.metric("CPU", f"{latest['cpu_score']:.1f}")
    col4.metric("Memory", f"{latest['memory_score']:.1f}")
    col5.metric("Disk", f"{latest['disk_score']:.1f}")
    
    if latest['recommendations']:
        st.info(f"💡 {latest['recommendations']}")
    
    st.divider()
    st.subheader("Grade Distribution")
    grade_dist = scores['grade'].value_counts().sort_index(ascending=False)
    st.bar_chart(grade_dist)
else:
    st.info("No performance scores yet")

st.divider()

# ============================================================================
# PREDICTIONS
# ============================================================================
st.subheader("🔮 Predictions")

predictions = pd.read_sql_query(
    "SELECT timestamp, device_name, metric_name, current_value, predicted_value, prediction_horizon_minutes, confidence FROM predictions ORDER BY timestamp DESC LIMIT 30",
    conn
)

if not predictions.empty:
    st.write(f"Total predictions: {len(predictions)}")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Avg Confidence", f"{predictions['confidence'].mean():.1%}")
    col2.metric("Max Confidence", f"{predictions['confidence'].max():.1%}")
    col3.metric("Min Confidence", f"{predictions['confidence'].min():.1%}")
    
    st.divider()
    st.subheader("Recent Predictions")
    st.dataframe(predictions.head(10), use_container_width=True, hide_index=True)
else:
    st.info("No predictions yet")
