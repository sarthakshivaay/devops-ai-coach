"""
Self-Service User Registration (operator role)
"""

import streamlit as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.session_handler import initialize_session, is_logged_in, set_login
from utils.user_manager import UserManager

st.set_page_config(page_title="Register", page_icon="🧾", layout="centered")

initialize_session()

if is_logged_in():
    st.info("You are already logged in. No need to register a new account.")
    if st.button("📊 Go to Overview", use_container_width=True, type="primary"):
        st.switch_page("pages/1_overview.py")
    st.stop()

st.title("🧾 Create Your Account")
st.subheader("Register as a DevOps AI Coach user")
st.write("---")

with st.form("register_form"):
    col1, col2 = st.columns(2)
    with col1:
        username = st.text_input("Username *", placeholder="Choose a username")
        email = st.text_input("Email *", placeholder="you@example.com")
    with col2:
        password = st.text_input("Password *", type="password", placeholder="At least 8 characters")
        password2 = st.text_input("Confirm Password *", type="password", placeholder="Repeat your password")

    consent = st.checkbox(
        "I understand that my usage may be logged for security and operational purposes."
    )

    submitted = st.form_submit_button("🧾 Register", use_container_width=True)

    if submitted:
        if not username or not password or not password2 or not email:
            st.error("❌ Username, email, and both password fields are required.")
        elif "@" not in email or "." not in email:
            st.error("❌ Please enter a valid email address.")
        elif password != password2:
            st.error("❌ Passwords do not match.")
        elif len(password) < 8:
            st.error("❌ Password must be at least 8 characters.")
        elif not consent:
            st.error("❌ Please accept the usage logging notice.")
        else:
            if UserManager.get_user_by_username(username):
                st.error("❌ This username is already taken. Please choose another.")
            elif UserManager.get_user_by_email(email):
                st.error("❌ This email is already registered. Try logging in or use another email.")
            else:
                ok = UserManager.create_user(
                    username=username,
                    password=password,
                    role="operator",
                    email=email,
                )
                if ok:
                    st.success("✅ Account created successfully!")
                    if set_login(username):
                        st.info("✨ Logged in as your new user. Redirecting…")
                        st.balloons()
                        st.rerun()
                else:
                    st.error("❌ Error creating account. Please contact the administrator.")
