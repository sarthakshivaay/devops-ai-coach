"""
Admin panel for user management and system monitoring
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import pandas as pd
from datetime import datetime, timedelta
from utils.session_handler import require_role
from utils.ui_helpers import render_user_header
from utils.user_manager import UserManager

# Page config
st.set_page_config(page_title="Admin Panel", page_icon="👑", layout="wide")

# Require admin role
require_role("admin")
render_user_header()

st.title("👑 Admin Panel")
st.write("Complete administrative control panel")

# Create tabs
tab1, tab2, tab3 = st.tabs(["👥 User Management", "📊 System Stats", "📝 Audit Logs"])

# ============================================================================
# TAB 1: USER MANAGEMENT
# ============================================================================
with tab1:
    st.header("👥 User Management")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("All Users")
        users = UserManager.get_all_users()
        
        if users:
            df = pd.DataFrame(users)
            st.dataframe(df, use_container_width=True, height=400)
        else:
            st.info("No users found")
    
    with col2:
        st.subheader("Quick Actions")
        
        # Create user
        with st.expander("➕ Create New User", expanded=False):
            new_username = st.text_input("Username", key="new_user")
            new_password = st.text_input("Password", type="password", key="new_pass")
            new_role = st.selectbox("Role", ["admin", "operator", "viewer"], key="new_role")
            
            if st.button("Create User"):
                if new_username and new_password:
                    if UserManager.create_user(new_username, new_password, new_role):
                        st.success(f"✅ User {new_username} created!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to create user")
                else:
                    st.warning("Please fill all fields")
        
        # Update user
        with st.expander("✏️ Update User", expanded=False):
            if users:
                user_to_update = st.selectbox(
                    "Select User",
                    options=[u['username'] for u in users],
                    key="update_user"
                )
                new_role_update = st.selectbox("New Role", ["admin", "operator", "viewer"], key="update_role")
                
                if st.button("Update Role"):
                    if UserManager.update_user_role(user_to_update, new_role_update):
                        st.success(f"✅ Updated {user_to_update} to {new_role_update}")
                        st.rerun()
                    else:
                        st.error("❌ Failed to update user")
        
        # Delete user
        with st.expander("🗑️ Delete User", expanded=False):
            if users:
                user_to_delete = st.selectbox(
                    "Select User",
                    options=[u['username'] for u in users if u['username'] != 'admin'],
                    key="delete_user"
                )
                
                if st.button("Delete User", type="secondary"):
                    if UserManager.delete_user(user_to_delete):
                        st.success(f"✅ Deleted user {user_to_delete}")
                        st.rerun()
                    else:
                        st.error("❌ Failed to delete user")

# ============================================================================
# TAB 2: SYSTEM STATS
# ============================================================================
with tab2:
    st.header("📊 System Statistics")
    
    # User stats
    if users:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Users", len(users))
        
        with col2:
            active_users = len([u for u in users if u.get('is_active', True)])
            st.metric("Active Users", active_users)
        
        with col3:
            admin_count = len([u for u in users if u.get('role') == 'admin'])
            st.metric("Admins", admin_count)
        
        # User roles breakdown
        st.subheader("Users by Role")
        role_counts = pd.DataFrame(users)['role'].value_counts()
        st.bar_chart(role_counts)
    else:
        st.info("No user data available")

# ============================================================================
# TAB 3: AUDIT LOGS (WITH ERROR HANDLING!)
# ============================================================================
with tab3:
    st.header("📝 Audit Logs")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        hours = st.slider("Last N hours", 1, 168, 24)
        limit = st.number_input("Max records", 10, 1000, 100)
    
    with col2:
        try:
            # Try to get audit logs
            audit_logs = UserManager.get_audit_logs(hours=hours, limit=limit)
            
            if audit_logs:
                st.write(f"**Showing {len(audit_logs)} most recent actions**")
                
                logs_df = pd.DataFrame(audit_logs)
                
                # Display metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Actions", len(audit_logs))
                with col2:
                    unique_users = logs_df['user_id'].nunique()
                    st.metric("Unique Users", unique_users)
                with col3:
                    unique_actions = logs_df['action'].nunique()
                    st.metric("Action Types", unique_actions)
                
                # Display logs table
                st.dataframe(logs_df, use_container_width=True, height=400)
                
                # Action breakdown
                st.subheader("Actions Breakdown")
                action_counts = logs_df['action'].value_counts()
                st.bar_chart(action_counts)
            else:
                st.info("ℹ️ No audit logs found for the selected time range")
        
        except Exception as e:
            st.warning("⚠️ Audit logs temporarily unavailable")
            st.info("The audit log feature is being initialized. User management functions are still available.")
            if st.button("🔄 Retry"):
                st.rerun()
