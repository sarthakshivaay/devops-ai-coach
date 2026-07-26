"""
UI helper functions for Streamlit dashboard - SESSION STATE ONLY
"""

import streamlit as st

def render_user_header():
    """
    Render user info in sidebar using ONLY session state
    NO DATABASE QUERIES - prevents errors on every page load
    """
    # Get from session state only
    username = st.session_state.get("username")
    user_role = st.session_state.get("user_role", "viewer")
    logged_in = st.session_state.get("logged_in", False)
    
    with st.sidebar:
        st.divider()
        st.subheader("👤 Current User")
        
        if logged_in and username:
            st.write(f"**{username}**")
            st.write(f"Role: {user_role}")
            
            if st.button("🚪 Log out", key="sidebar_logout", use_container_width=True):
                # Clear session state
                st.session_state.username = None
                st.session_state.user_role = None
                st.session_state.logged_in = False
                st.rerun()
        else:
            st.write("❌ Not logged in")
            if st.button("🔑 Go to Login", key="sidebar_login", use_container_width=True):
                st.switch_page("pages/0_Login.py")
        
        st.divider()
