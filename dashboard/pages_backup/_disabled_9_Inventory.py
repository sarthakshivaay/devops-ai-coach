import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "/Users/sarthaktyagi/devops-ai-coach-mac/data/metrics_mac.db"

@st.cache_resource
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

st.title("📦 Inventory")

conn = get_connection()
tables = pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
)["name"].tolist()

if "inventory" not in tables:
    st.info("Inventory table not available.")
else:
    inv = pd.read_sql_query("SELECT * FROM inventory", conn)
    if inv.empty:
        st.info("No inventory data yet.")
    else:
        st.dataframe(inv, use_container_width=True, hide_index=True)
