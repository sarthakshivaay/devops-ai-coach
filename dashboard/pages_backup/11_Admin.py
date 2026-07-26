import streamlit as st
from sqlalchemy import text

from auth.decorators import roles_required, get_current_user, login_required
from config.database import engine
from utils.user_manager import list_users, create_user, set_user_active, change_user_role, reset_user_password
from utils.audit_logger import log_action, list_audit_logs


st.set_page_config(page_title="Admin Panel - DevOps AI Coach", page_icon="🛠️", layout="wide")


def get_system_summary():
    with engine.connect() as conn:
        users_count = conn.execute(text("SELECT COUNT(*) FROM users")).scalar()
        devices_count = conn.execute(text("SELECT COUNT(*) FROM devices")).scalar()
    return users_count, devices_count


def render_summary():
    users_count, devices_count = get_system_summary()
    c1, c2 = st.columns(2)
    c1.metric("Users", users_count)
    c2.metric("Devices", devices_count)

# --- rest of file stays the same below this line ---

def render_users_section(current_user):
    st.subheader("User Management")

    users = list_users()
    st.table(
        [
            {
                "ID": u["user_id"],
                "Username": u["username"],
                "Email": u["email"],
                "Role": u["role"],
                "Active": u["is_active"],
                "Last Login": u["last_login"],
            }
            for u in users
        ]
    )

    st.markdown("---")
    st.markdown("### Create New User")

    with st.form("create_user_form"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        role = st.selectbox("Role", ["admin", "operator", "viewer"])
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Create User", type="primary")

    if submitted:
        if not username or not email or not password:
            st.error("Username, email, and password are required.")
        else:
            try:
                user_id = create_user(username.strip(), email.strip(), role, password)
                log_action(current_user["user_id"], "create_user", "user", str(user_id))
                st.success(f"User created with ID {user_id}")
                st.rerun()
            except Exception as e:
                st.error(f"Error creating user: {e}")
                log_action(current_user["user_id"], "create_user", "user", status="failed", message=str(e))

    st.markdown("---")
    st.markdown("### Modify Existing User")

    if not users:
        st.info("No users to modify.")
        return

    id_to_label = {u["user_id"]: f"{u['user_id']} - {u['username']} ({u['role']})" for u in users}
    selected_id = st.selectbox("Select user", options=list(id_to_label.keys()), format_func=lambda x: id_to_label[x])

    col1, col2, col3 = st.columns(3)
    with col1:
        new_role = st.selectbox("New role", ["admin", "operator", "viewer"])
        if st.button("Change role"):
            change_user_role(selected_id, new_role)
            log_action(current_user["user_id"], "change_role", "user", str(selected_id))
            st.success("Role updated.")
            st.rerun()
    with col2:
        if st.button("Deactivate user"):
            set_user_active(selected_id, False)
            log_action(current_user["user_id"], "deactivate_user", "user", str(selected_id))
            st.success("User deactivated.")
            st.rerun()
    with col3:
        if st.button("Activate user"):
            set_user_active(selected_id, True)
            log_action(current_user["user_id"], "activate_user", "user", str(selected_id))
            st.success("User activated.")
            st.rerun()

    st.markdown("#### Reset Password")
    new_pw = st.text_input("New password", type="password", key="reset_pw")
    if st.button("Reset password"):
        if not new_pw:
            st.error("Password required.")
        else:
            reset_user_password(selected_id, new_pw)
            log_action(current_user["user_id"], "reset_password", "user", str(selected_id))
            st.success("Password reset.")


def render_settings_section():
    st.subheader("System Settings (read-only for now)")
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT setting_key, setting_value, setting_type, updated_at "
                "FROM system_settings ORDER BY setting_key"
            )
        ).mappings().all()
    if not rows:
        st.info("No settings found. Run the Setup wizard first.")
        return
    st.table(
        [
            {
                "Key": r["setting_key"],
                "Value": r["setting_value"],
                "Type": r["setting_type"],
                "Updated At": r["updated_at"],
            }
            for r in rows
        ]
    )


def render_audit_section():
    st.subheader("Recent Activity (Audit Log)")
    logs = list_audit_logs(limit=50)
    if not logs:
        st.info("No audit log entries yet.")
        return
    st.table(
        [
            {
                "ID": l["log_id"],
                "User ID": l["user_id"],
                "Action": l["action"],
                "Resource": f"{l['resource_type']}:{l['resource_id']}",
                "Status": l["status"],
                "Message": l["error_message"],
                "Time": l["timestamp"],
            }
            for l in logs
        ]
    )


def main():
    login_required()
    roles_required(["admin"])
    current_user = get_current_user()

    st.title("🛠️ Admin Panel")

    render_summary()

    tab1, tab2, tab3 = st.tabs(["Users", "Settings", "Audit Log"])

    with tab1:
        render_users_section(current_user)
    with tab2:
        render_settings_section()
    with tab3:
        render_audit_section()


if __name__ == "__main__":
    main()
