"""
Friend-Friendly Setup - Initial System Configuration & Sharing
"""

import streamlit as st
import sys
from pathlib import Path
import socket

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Setup & Share", page_icon="🔧", layout="wide")

from utils.session_handler import require_login, get_current_user
from utils.db_postgres import db

# Require login
require_login()
user = get_current_user()


def get_local_ip() -> str:
    """Detect local IP for LAN sharing, fallback to localhost."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # does not need to be reachable
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"


PORT = "8501"
SERVER_IP = get_local_ip()
SERVER_URL = f"http://{SERVER_IP}:{PORT}"


def is_setup_complete():
    """Check if initial setup is done."""
    try:
        if not db.table_exists("system_settings"):
            return False
        result = db.execute_query(
            "SELECT COUNT(*) as count FROM system_settings WHERE setting_key = 'system_name'"
        )
        return result and result[0]["count"] > 0
    except Exception:
        return False


def save_setting(key: str, value: str, setting_type: str = "string", description: str = ""):
    """Save a system setting."""
    try:
        if not db.table_exists("system_settings"):
            st.warning("⚠️ system_settings table doesn't exist yet; keeping values in session only.")
            if "system_settings" not in st.session_state:
                st.session_state["system_settings"] = {}
            st.session_state["system_settings"][key] = {
                "value": value,
                "type": setting_type,
                "description": description,
            }
            return

        query = """
            INSERT INTO system_settings (setting_key, setting_value, setting_type, description)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (setting_key)
            DO UPDATE SET 
                setting_value = EXCLUDED.setting_value,
                setting_type = EXCLUDED.setting_type,
                description = EXCLUDED.description,
                updated_at = CURRENT_TIMESTAMP
        """
        db.execute_query(query, (key, value, setting_type, description))
    except Exception as e:
        st.error(f"Error saving setting: {e}")
        if "system_settings" not in st.session_state:
            st.session_state["system_settings"] = {}
        st.session_state["system_settings"][key] = {
            "value": value,
            "type": setting_type,
            "description": description,
        }


def main():
    if user.get("role") != "admin":
        st.error("❌ Admin access required for setup")
        st.stop()

    st.title("🔧 Setup & Device Onboarding")
    st.caption("First configure the system, then share a simple agent command so friends can auto-register their devices.")
    st.write("---")

    tab1, tab2 = st.tabs(["⚙️ System Setup Wizard", "👥 Let Friends Add Devices"])

    # --------------------------
    # TAB 1: System Setup
    # --------------------------
    with tab1:
        st.subheader("⚙️ System Configuration")

        if is_setup_complete():
            st.success("✅ Setup already completed!")
            st.info("You can adjust settings later in the Admin panel (Users & Roles page).")
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("📊 Go to Overview"):
                    st.switch_page("pages/1_overview.py")
            with col_b:
                if st.button("🖥️ Go to Devices"):
                    st.switch_page("pages/2_Devices.py")
            st.write("---")

        if "setup_step" not in st.session_state:
            st.session_state["setup_step"] = 1

        step = st.session_state["setup_step"]

        # Step 1: System Info
        if step == 1:
            st.header("Step 1️⃣: System Information")

            system_name = st.text_input("System Name", value="DevOps AI Coach", key="sys_name")
            organization_name = st.text_input("Organization Name", value="Your Organization", key="org_name")
            timezone = st.selectbox(
                "Timezone",
                ["Europe/Berlin", "UTC", "America/New_York", "Asia/Tokyo"],
                index=0,
                key="tz",
            )

            st.write("---")
            if st.button("Save and Continue ➜", type="primary"):
                save_setting("system_name", system_name, "string", "System display name")
                save_setting("organization_name", organization_name, "string", "Organization name")
                save_setting("timezone", timezone, "string", "System timezone")
                st.session_state["setup_step"] = 2
                st.rerun()

        # Step 2: Alert Thresholds
        elif step == 2:
            st.header("Step 2️⃣: Alert Thresholds")

            st.write("Set default alert thresholds for system monitoring:")

            col1, col2, col3 = st.columns(3)
            with col1:
                cpu = st.number_input("CPU Threshold (%)", min_value=1, max_value=100, value=80, key="cpu_th")
            with col2:
                mem = st.number_input("Memory Threshold (%)", min_value=1, max_value=100, value=85, key="mem_th")
            with col3:
                disk = st.number_input("Disk Threshold (%)", min_value=1, max_value=100, value=90, key="disk_th")

            st.write("---")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("⬅️ Back"):
                    st.session_state["setup_step"] = 1
                    st.rerun()
            with col2:
                if st.button("Save and Continue ➜", type="primary"):
                    save_setting("cpu_threshold", str(cpu), "integer", "CPU alert threshold (%)")
                    save_setting("memory_threshold", str(mem), "integer", "Memory alert threshold (%)")
                    save_setting("disk_threshold", str(disk), "integer", "Disk alert threshold (%)")
                    st.session_state["setup_step"] = 3
                    st.rerun()

        # Step 3: Complete
        elif step == 3:
            st.header("Step 3️⃣: Setup Complete! 🎉")

            st.success("✅ Basic setup is complete!")
            st.write("You can refine settings later in the Admin / Settings pages.")
            st.write("---")
            st.subheader("📋 Configuration Summary:")

            if "system_settings" in st.session_state:
                settings = st.session_state["system_settings"]
                for key, data in settings.items():
                    st.write(f"**{key}**: {data['value']}")

            st.write("---")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("⬅️ Back"):
                    st.session_state["setup_step"] = 2
                    st.rerun()
            with col2:
                if st.button("Go to Overview Dashboard 📊", type="primary"):
                    st.session_state["setup_step"] = 1
                    st.balloons()
                    st.switch_page("pages/1_overview.py")

    # --------------------------
    # TAB 2: Friend Onboarding
    # --------------------------
    with tab2:
        st.header("👥 Let Friends Add Their Own Devices")

        st.markdown(
            f"""
**Goal:** Your friend runs **one command** on their machine, then their device appears on the **Devices** page.

### 1️⃣ Give them this URL (same network)

- URL: `{SERVER_URL}`  
- They open it in a browser and log in with a user account you created for them  
  (use your existing *Admin / Users* page to create accounts).
"""
        )

        st.write("---")
        st.subheader("2️⃣ Ask them to run this on their machine")

        linux_cmd = f'curl "{SERVER_URL}/install_agent.sh" | bash'
        windows_cmd = (
            f'powershell -Command "iwr -UseBasicParsing {SERVER_URL}/install_agent.ps1 | Invoke-Expression"'
        )

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**🐧 Linux / macOS (server or laptop)**")
            st.code(linux_cmd, language="bash")
        with col2:
            st.markdown("**🪟 Windows (PowerShell)**")
            st.code(windows_cmd, language="powershell")

        st.markdown(
            """
Explain it to them like this:

> "Open the DevOps AI Coach in your browser, log in,  
> then copy-paste this command into your terminal (or PowerShell).  
> After it finishes, your device will show up on the **Devices** page automatically."
"""
        )

        st.write("---")
        st.subheader("3️⃣ Verify device shows up")

        st.markdown(
            """
- Go to the **Devices** page.  
- You should see a new device with their IP and status **Active** once the agent connects.  
- If needed, you can also add their device manually from the Devices page for demos.
"""
        )

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🖥️ Open Devices Page", type="primary"):
                st.switch_page("pages/2_Devices.py")
        with col_b:
            st.info("Create / manage user accounts from your existing Admin / Users page in the sidebar.")


if __name__ == "__main__":
    main()
