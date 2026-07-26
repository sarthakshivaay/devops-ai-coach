import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "/Users/sarthaktyagi/devops-ai-coach-mac/data/metrics_mac.db"

@st.cache_resource
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

st.title("🔗 Integrations (Webhooks)")

conn = get_connection()
tables = pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
)["name"].tolist()

if "webhooks" not in tables:
    st.info("Webhooks table not available.")
else:
    hooks = pd.read_sql_query("SELECT * FROM webhooks", conn)
    if hooks.empty:
        st.info("No webhooks configured yet.")
    else:
        st.dataframe(hooks, use_container_width=True, hide_index=True)
