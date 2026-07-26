import streamlit as st
from typing import List
from auth.rbac import has_role


def get_current_user():
    return st.session_state.get("user")


def login_required():
    user = get_current_user()
    if not user:
        st.warning("Please log in to access this page.")
        st.stop()


def roles_required(allowed_roles: List[str]):
    user = get_current_user()
    if not user:
        st.warning("Please log in to access this page.")
        st.stop()
    role = user.get("role")
    if not has_role(role, allowed_roles):
        st.error("You do not have permission to view this page.")
        st.stop()
