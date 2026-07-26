import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "/Users/sarthaktyagi/devops-ai-coach-mac/data/metrics_mac.db"

@st.cache_resource
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

st.title("⚙️ Admin - Users")

conn = get_connection()
tables = pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
)["name"].tolist()

if "users" not in tables:
    st.info("Users table not available.")
else:
    users = pd.read_sql_query(
        "SELECT id, username, role, created_at FROM users", conn
    )
    if users.empty:
        st.info("No users found in database.")
    else:
        st.dataframe(users, use_container_width=True, hide_index=True)
