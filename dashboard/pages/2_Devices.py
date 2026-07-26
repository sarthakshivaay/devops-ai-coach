"""
Enterprise Device Management - Auto-Registered & Manual Devices
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Devices", page_icon="🖥️", layout="wide")

from utils.session_handler import require_login, get_current_user
from utils.db_postgres import db

require_login()
user = get_current_user()

st.title("🖥️ Devices")
st.caption("Devices are auto-registered by the agent and can also be added manually here.")
st.write("---")

# =========================
# Load devices & metrics
# =========================
col1, col2, col3, col4 = st.columns(4)

try:
    username = user.get("username")
    role = user.get("role", "viewer")

    if role == "admin":
        devices = db.execute_query("SELECT * FROM devices ORDER BY created_at DESC")
    else:
        devices = db.execute_query(
            """
            SELECT *
            FROM devices
            WHERE owner = %s OR owner IS NULL
            ORDER BY created_at DESC
            """,
            (username,),
        )
    if devices:
        df = pd.DataFrame(devices)

        # Ensure expected columns exist
        if "owner" not in df.columns:
            df["owner"] = "unassigned"

        total_devices = len(df)
        active_devices = len(df[df["status"] == "active"]) if "status" in df.columns else 0
        offline_devices = len(df[df["status"] == "offline"]) if "status" in df.columns else 0
        warning_devices = len(df[df["status"] == "warning"]) if "status" in df.columns else 0

        with col1:
            st.metric("Total Devices", total_devices)
        with col2:
            st.metric("Active", active_devices)
        with col3:
            st.metric("Offline", offline_devices)
        with col4:
            st.metric("Warning", warning_devices)
    else:
        df = pd.DataFrame()
        with col1:
            st.metric("Total Devices", 0)
        with col2:
            st.metric("Active", 0)
        with col3:
            st.metric("Offline", 0)
        with col4:
            st.metric("Warning", 0)
except Exception as e:
    st.error(f"❌ Error loading devices: {e}")
    df = pd.DataFrame()

st.write("---")

# =========================
# Top actions
# =========================
top_left, top_right = st.columns([3, 1])

with top_left:
    if st.button("🔄 Refresh list"):
        st.rerun()

with top_right:
    st.markdown(
        "<div style='text-align:right;'>"
        "<span style='font-size:14px;color:gray;'>Quick test or demo?</span><br>",
        unsafe_allow_html=True,
    )
    register_click = st.button("➕ Register device manually", type="primary", use_container_width=True)

st.write("---")

# =========================
# Device table (friend-friendly)
# =========================
st.subheader("📋 Device Inventory")

if df.empty:
    st.info(
        "No devices registered yet. "
        "Ask a friend to run the agent command from the **Setup** page, "
        "or use **Register device manually** below for a quick demo."
    )
else:
    # Minimal, clear columns: name, IP, tags, status, owner
    display_df = pd.DataFrame()
    display_df["Name"] = df.get("device_name", pd.Series([""] * len(df)))
    display_df["IP"] = df.get("ip_address", pd.Series([""] * len(df)))
    display_df["Tags"] = df.get("tags", pd.Series([""] * len(df)))
    display_df["Owner"] = df.get("owner", pd.Series(["unassigned"] * len(df)))

    status_raw = df.get("status", pd.Series(["unknown"] * len(df)))
    status_map = {
        "active": "🟢 Active",
        "offline": "🔴 Offline",
        "warning": "🟡 Warning",
        "maintenance": "🔵 Maintenance",
    }
    display_df["Status"] = status_raw.map(lambda x: status_map.get(str(x), str(x)))

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Name": st.column_config.TextColumn("Name", width="medium"),
            "IP": st.column_config.TextColumn("IP", width="medium"),
            "Tags": st.column_config.TextColumn("Tags", width="large"),
            "Status": st.column_config.TextColumn("Status", width="small"),
            "Owner": st.column_config.TextColumn("Owner", width="medium"),
        },
        height=380,
    )

    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Export full devices CSV",
        data=csv,
        file_name=f"devices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
    )

st.write("---")

# =========================
# Manual add section (for demos & non-technical users)
# =========================
st.subheader("➕ Register Device Manually")

st.markdown(
    """
Use this when:

- You want to quickly **demo** the dashboard.
- Your friend is not comfortable running the agent yet.
- You want to represent a device that is monitored by another tool.
"""
)

with st.form("manual_add_device", clear_on_submit=True):
    c1, c2 = st.columns(2)

    with c1:
        device_name = st.text_input("Device name *", placeholder="e.g., Friend-Laptop-01")
        ip_address = st.text_input("IP address (optional)", placeholder="e.g., 192.168.1.50")
        tags = st.text_input("Tags (comma-separated)", placeholder="e.g., team=backend, env=dev")

    with c2:
        device_type = st.selectbox(
            "Device type *",
            ["server", "workstation", "laptop", "router", "switch", "firewall", "container", "vm", "other"],
        )
        owner = st.text_input("Owner", value=user.get("username", "unassigned"))
        description = st.text_area("Description", placeholder="Short note about this device (optional)")

    submitted = st.form_submit_button("💾 Save device", type="primary")

    if submitted:
        if not device_name or not device_type:
            st.warning("Please fill in at least **Device name** and **Device type**.")
        else:
            try:
                query = """
                    INSERT INTO devices
                    (device_name, ip_address, device_type, location, os_type, description, status, created_at, tags, owner)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), %s, %s)
                """
                # Keep optional fields simple: location/os_type empty here
                db.execute_query(
                    query,
                    (
                        device_name,
                        ip_address or None,
                        device_type,
                        None,            # location
                        None,            # os_type
                        description or "",
                        "active",
                        tags or "",
                        owner or "unassigned",
                    ),
                )
                st.success(f"✅ Device '{device_name}' registered.")
                st.balloons()
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error adding device: {e}")

st.write("---")
st.caption(
    "Tip: For real monitoring, prefer the agent command from the **Setup** page. "
    "Manual devices are great for demos and quick testing."
)
