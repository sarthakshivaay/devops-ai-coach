import streamlit as st
from sqlalchemy import text

from config.database import engine
from auth.decorators import roles_required

st.set_page_config(page_title="Setup Wizard - DevOps AI Coach", page_icon="🧙", layout="centered")


def is_setup_complete():
    with engine.connect() as conn:
        res = conn.execute(
            text("SELECT COUNT(*) FROM system_settings WHERE setting_key = 'system_name'")
        ).scalar()
        return res and res > 0


def save_setting(key: str, value: str, setting_type: str = "string", description: str = ""):
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO system_settings (setting_key, setting_value, setting_type, description)
                VALUES (:k, :v, :t, :d)
                ON CONFLICT (setting_key)
                DO UPDATE SET setting_value = EXCLUDED.setting_value,
                              setting_type = EXCLUDED.setting_type,
                              description = EXCLUDED.description,
                              updated_at = CURRENT_TIMESTAMP
                """
            ),
            {"k": key, "v": value, "t": setting_type, "d": description},
        )


def main():
    roles_required(["admin"])
    st.title("🧙 First-Time Setup Wizard")

    if is_setup_complete():
        st.success("Setup already completed. You can adjust settings later in the Admin panel.")
        if hasattr(st, "switch_page"):
            if st.button("Go to Overview"):
                st.switch_page("pages/1_overview.py")
        return

    st.info("Complete these steps to configure your system.")

    step = st.session_state.get("setup_step", 1)

    if step == 1:
        st.header("Step 1: System Info")
        system_name = st.text_input("System Name", value="DevOps AI Coach")
        organization_name = st.text_input("Organization Name", value="Your Organization")
        timezone = st.text_input("Timezone", value="Europe/Berlin")

        if st.button("Save and Continue ➜"):
            save_setting("system_name", system_name, "string", "System display name")
            save_setting("organization_name", organization_name, "string", "Organization name")
            save_setting("timezone", timezone, "string", "System timezone")
            st.session_state["setup_step"] = 2
            st.rerun()

    elif step == 2:
        st.header("Step 2: Alert Thresholds (Defaults)")
        cpu = st.number_input("CPU Threshold (%)", min_value=1, max_value=100, value=80)
        mem = st.number_input("Memory Threshold (%)", min_value=1, max_value=100, value=85)
        disk = st.number_input("Disk Threshold (%)", min_value=1, max_value=100, value=90)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("⬅️ Back"):
                st.session_state["setup_step"] = 1
                st.rerun()
        with col2:
            if st.button("Save and Continue ➜"):
                save_setting("cpu_threshold", str(cpu), "integer", "CPU alert threshold (%)")
                save_setting("memory_threshold", str(mem), "integer", "Memory alert threshold (%)")
                save_setting("disk_threshold", str(disk), "integer", "Disk alert threshold (%)")
                st.session_state["setup_step"] = 3
                st.rerun()

    elif step == 3:
        st.header("Step 3: Finish")
        st.success("Basic setup is complete!")
        st.write("You can refine settings later in the Admin panel.")

        if hasattr(st, "switch_page"):
            if st.button("Go to Overview Dashboard"):
                st.session_state["setup_step"] = 1
                st.switch_page("pages/1_overview.py")

if __name__ == "__main__":
    main()
