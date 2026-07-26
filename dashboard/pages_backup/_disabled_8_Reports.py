import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "/Users/sarthaktyagi/devops-ai-coach-mac/data/metrics_mac.db"

@st.cache_resource
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

st.title("📋 Reports")

conn = get_connection()

reports = pd.read_sql_query(
    """
    SELECT id, device_id, title, generated_at, date_from, date_to, report_type
    FROM reports
    ORDER BY generated_at DESC
    """,
    conn,
)

if reports.empty:
    st.info("No reports recorded yet.")
else:
    st.dataframe(reports, use_container_width=True, hide_index=True)
