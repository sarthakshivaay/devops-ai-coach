from auth.decorators import login_required, get_current_user
import streamlit as st
from auth.decorators import login_required, roles_required, get_current_user
import streamlit as st

login_required()
roles_required(["admin", "operator"])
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

st.set_page_config(page_title="Analytics", layout="wide")
st.title("📈 System Analytics")

conn = get_connection()

metrics_df = pd.read_sql_query("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 200", conn)

if not metrics_df.empty:
    st.subheader(f"Latest Metrics ({len(metrics_df)} records)")
    st.dataframe(metrics_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    st.subheader("Metric Trends")
    chart_data = metrics_df.sort_values("timestamp").set_index("timestamp")[
        ["cpu_percent", "memory_percent", "disk_percent"]
    ]
    st.line_chart(chart_data)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Avg CPU %", f"{metrics_df['cpu_percent'].mean():.1f}%")
    col2.metric("Avg Memory %", f"{metrics_df['memory_percent'].mean():.1f}%")
    col3.metric("Avg Disk %", f"{metrics_df['disk_percent'].mean():.1f}%")
else:
    st.warning("No metrics data")
