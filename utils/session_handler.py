"""
Session state handler for persistent login - COMPLETE VERSION
"""

import streamlit as st
from utils.db_postgres import db

def initialize_session():
    """Initialize session state variables"""
    if "username" not in st.session_state:
        st.session_state.username = None
    if "user_role" not in st.session_state:
        st.session_state.user_role = None
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "session_initialized" not in st.session_state:
        st.session_state.session_initialized = True

def set_login(username: str) -> bool:
    """Set user as logged in"""
    try:
        if not db.table_exists('users'):
            print("❌ Users table does not exist")
            return False
        
        query = "SELECT role FROM users WHERE username = %s AND is_active = TRUE"
        result = db.execute_query(query, (username,))
        
        if result and len(result) > 0:
            st.session_state.username = username
            st.session_state.user_role = result[0].get('role', 'viewer')
            st.session_state.logged_in = True
            st.session_state.session_initialized = True
            print(f"✅ User {username} logged in as {st.session_state.user_role}")
            return True
        else:
            print(f"❌ User {username} not found or inactive")
            return False
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False

def logout():
    """Clear session state"""
    st.session_state.username = None
    st.session_state.user_role = None
    st.session_state.logged_in = False
    st.session_state.session_initialized = False
    print("✅ User logged out")

def is_logged_in() -> bool:
    """Check if user is logged in"""
    initialize_session()
    return (st.session_state.get("logged_in", False) and 
            st.session_state.get("username") is not None)

def get_current_user() -> dict:
    """Get current user info as dict"""
    if not is_logged_in():
        return None
    return {
        "username": st.session_state.get("username", ""),
        "role": st.session_state.get("user_role", "viewer"),
        "user_id": None
    }

def get_user_role() -> str:
    """Get current user role"""
    return st.session_state.get("user_role", "viewer")

def require_login():
    """Require user to be logged in - redirect if not"""
    initialize_session()
    if not is_logged_in():
        st.warning("⚠️ Please login first")
        st.info("👉 Click the button below to go to the login page")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔑 Go to Login Page", key="require_login_btn", use_container_width=True):
                st.switch_page("pages/0_Login.py")
        st.stop()
    return get_current_user()

def require_role(required_role: str):
    """Require specific role"""
    user = require_login()
    user_role = get_user_role()
    if user_role == 'admin':
        return user
    if user_role != required_role:
        st.error(f"⛔ {required_role.title()} access required")
        st.info(f"Your role: **{user_role}**")
        st.stop()
    return user

# ALL ALIASES for backward compatibility
login_required = require_login
roles_required = require_role
