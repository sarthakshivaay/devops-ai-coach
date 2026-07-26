import streamlit as st
from sqlalchemy import text

from config.database import engine
from auth.password_hasher import PasswordHasher
from auth.session_manager import SessionManager

st.set_page_config(page_title="Login - DevOps AI Coach", page_icon="🔐", layout="centered")

session_manager = SessionManager()


def authenticate(username: str, password: str):
    with engine.connect() as conn:
        result = conn.execute(
            text(
                "SELECT user_id, username, email, password_hash, role, is_active "
                "FROM users WHERE username = :u"
            ),
            {"u": username},
        ).mappings().first()

    if not result:
        return None, "Invalid username or password"

    if not result["is_active"]:
        return None, "Account is disabled"

    if not PasswordHasher.verify_password(password, result["password_hash"]):
        return None, "Invalid username or password"

    user = {
        "user_id": result["user_id"],
        "username": result["username"],
        "email": result["email"],
        "role": result["role"],
    }

    session_id = session_manager.create_session(
        user_id=result["user_id"],
        data={"username": result["username"], "role": result["role"]},
    )
    return (user, session_id), None


def main():
    st.title("🔐 DevOps AI Coach - Login")

    if "user" in st.session_state and st.session_state.get("user"):
        user = st.session_state["user"]
        st.success(f"Already logged in as {user['username']} ({user['role']})")
        if st.button("Log out", type="secondary"):
            st.session_state.clear()
            st.experimental_rerun()
        return

    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username", value="", autocomplete="username")
        password = st.text_input("Password", type="password", autocomplete="current-password")
        remember_me = st.checkbox("Remember me", value=True)
        submitted = st.form_submit_button("Login", type="primary")

    if submitted:
        if not username or not password:
            st.error("Please enter both username and password.")
            return

        with st.spinner("Authenticating..."):
            result, error = authenticate(username.strip(), password)

        if error:
            st.error(error)
            return

        (user, session_id) = result

        st.session_state["user"] = user
        st.session_state["session_id"] = session_id
        st.session_state["remember_me"] = remember_me

        st.success(f"Welcome, {user['username']}!")
        st.experimental_rerun()


if __name__ == "__main__":
    main()
