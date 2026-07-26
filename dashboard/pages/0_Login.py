"""
Login Page - PostgreSQL Authentication (Users & Operators)
"""

import streamlit as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.session_handler import initialize_session, set_login, is_logged_in, logout
from utils.user_manager import UserManager

st.set_page_config(page_title="Login", page_icon="🔑", layout="centered")

initialize_session()

if is_logged_in():
    st.success(
        f"✅ Already logged in as {st.session_state.get('username')} "
        f"({st.session_state.get('user_role')})"
    )
    st.write("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📊 Go to Overview", use_container_width=True, type="primary"):
            st.switch_page("pages/1_overview.py")
    with col2:
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()
    st.stop()

st.title("🔑 DevOps AI Coach")
st.subheader("Sign in to your workspace")
st.write("---")

with st.form("login_form"):
    username = st.text_input("Username", placeholder="Enter your username")
    password = st.text_input("Password", type="password", placeholder="Enter your password")

    submitted = st.form_submit_button("🔓 Login", use_container_width=True)

    if submitted:
        if not username or not password:
            st.error("❌ Please enter both username and password")
        else:
            user = UserManager.verify_user(username, password)
            if user:
                if set_login(username):
                    st.success(f"✅ Welcome, {username}!")
                    st.balloons()
                    st.info("✨ Redirecting to overview...")
                    st.rerun()
                else:
                    st.error("❌ Login failed - session error")
            else:
                st.error("❌ Invalid username or password")

st.write("---")
st.caption(
    "Don’t have an account yet? Use the **Register** page in the sidebar, "
    "or ask your administrator to create one for you."
)
