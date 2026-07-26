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

st.set_page_config(page_title="Cost Analysis", layout="wide")
st.title("💰 Cost Analysis")

conn = get_connection()

costs = pd.read_sql_query(
    "SELECT timestamp, device_name, cpu_hours, memory_hours, estimated_hourly_usd, estimated_daily_usd, main_consumer_process FROM cost_analysis ORDER BY timestamp DESC",
    conn
)

if not costs.empty:
    st.subheader("Cost Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Records", len(costs))
    col2.metric("Avg Hourly $", f"${costs['estimated_hourly_usd'].mean():.2f}")
    col3.metric("Avg Daily $", f"${costs['estimated_daily_usd'].mean():.2f}")
    col4.metric("Total CPU Hours", f"{costs['cpu_hours'].sum():.1f}")
    
    st.divider()
    
    st.subheader("Cost Trends")
    trends = costs.sort_values("timestamp").set_index("timestamp")[
        ["estimated_hourly_usd", "estimated_daily_usd"]
    ]
    st.line_chart(trends)
    
    st.divider()
    
    st.subheader("Cost Details")
    st.dataframe(costs.head(20), use_container_width=True, hide_index=True)
else:
    st.info("No cost data available")
