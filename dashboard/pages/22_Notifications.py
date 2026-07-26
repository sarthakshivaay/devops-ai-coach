"""
Notification Settings - Email & Alert Configuration
"""

import streamlit as st
import sys
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Notifications", page_icon="🔔", layout="wide")

from utils.session_handler import require_login, get_current_user
from utils.db_postgres import db

require_login()

st.title("🔔 Notification Settings")
st.write("---")

user = get_current_user()
username = user.get("username") if isinstance(user, dict) else str(user)

# Ensure settings table exists
def ensure_notification_table():
    create_sql = """
    CREATE TABLE IF NOT EXISTS notification_settings (
        id SERIAL PRIMARY KEY,
        username VARCHAR(255) NOT NULL UNIQUE,
        email_enabled BOOLEAN DEFAULT FALSE,
        email_address VARCHAR(255),
        smtp_server VARCHAR(255),
        smtp_port INTEGER,
        channels JSONB,
        severity_filters JSONB,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    try:
        db.execute_query(create_sql)
    except Exception:
        # Fail silently, UI will show no settings
        pass

ensure_notification_table()


def load_settings(username: str):
    try:
        rows = db.execute_query(
            "SELECT * FROM notification_settings WHERE username = %s",
            (username,),
        )
        return rows[0] if rows else None
    except Exception:
        return None


def save_settings(
    username: str,
    email_enabled: bool,
    email_address: str,
    smtp_server: str,
    smtp_port: int,
    channels: dict,
    severity_filters: dict,
):
    upsert_sql = """
    INSERT INTO notification_settings (
        username,
        email_enabled,
        email_address,
        smtp_server,
        smtp_port,
        channels,
        severity_filters,
        updated_at
    )
    VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, NOW())
    ON CONFLICT (username) DO UPDATE
    SET
        email_enabled = EXCLUDED.email_enabled,
        email_address = EXCLUDED.email_address,
        smtp_server = EXCLUDED.smtp_server,
        smtp_port = EXCLUDED.smtp_port,
        channels = EXCLUDED.channels,
        severity_filters = EXCLUDED.severity_filters,
        updated_at = NOW();
    """
    db.execute_query(
        upsert_sql,
        (
            username,
            email_enabled,
            email_address,
            smtp_server,
            smtp_port,
            json.dumps(channels),
            json.dumps(severity_filters),
        ),
    )


# Load current settings with safe defaults
existing = load_settings(username) or {}
if not isinstance(existing, dict):
    existing = {}

st.subheader("📧 Email Notification Settings")

with st.form("email_settings"):
    st.write("Configure email notifications for alerts")

    col1, col2 = st.columns(2)

    with col1:
        email_enabled = st.checkbox(
            "Enable Email Notifications",
            value=bool(existing.get("email_enabled", False)),
        )

        email_address = st.text_input(
            "Email Address",
            value=existing.get("email_address") or "",
            placeholder="user@example.com",
        )

    with col2:
        smtp_server = st.text_input(
            "SMTP Server",
            value=existing.get("smtp_server") or "smtp.gmail.com",
        )

        smtp_port = st.number_input(
            "SMTP Port",
            value=int(existing.get("smtp_port") or 587),
            min_value=1,
            max_value=65535,
        )

    submitted = st.form_submit_button("💾 Save Email Settings", type="primary")

    if submitted:
        channels = (
            existing.get("channels")
            if isinstance(existing.get("channels"), dict)
            else {}
        )
        severity_filters = (
            existing.get("severity_filters")
            if isinstance(existing.get("severity_filters"), dict)
            else {}
        )

        save_settings(
            username,
            email_enabled,
            email_address,
            smtp_server,
            int(smtp_port),
            channels,
            severity_filters,
        )

        st.success("✅ Email settings saved!")
        existing = load_settings(username) or {}
        if not isinstance(existing, dict):
            existing = {}

st.write("---")
st.subheader("🔔 Alert Channels")

existing_channels = (
    existing.get("channels") if isinstance(existing.get("channels"), dict) else {}
)

col1, col2, col3 = st.columns(3)
with col1:
    ch_email = st.checkbox("📧 Email", value=existing_channels.get("email", True))
with col2:
    ch_slack = st.checkbox("💬 Slack", value=existing_channels.get("slack", False))
with col3:
    ch_sms = st.checkbox("📱 SMS", value=existing_channels.get("sms", False))

st.write("---")
st.subheader("⚙️ Severity Filters")

existing_sev = (
    existing.get("severity_filters")
    if isinstance(existing.get("severity_filters"), dict)
    else {}
)

col1, col2, col3, col4 = st.columns(4)
with col1:
    sev_critical = st.checkbox("🔴 Critical", value=existing_sev.get("critical", True))
with col2:
    sev_high = st.checkbox("🟠 High", value=existing_sev.get("high", True))
with col3:
    sev_medium = st.checkbox("🟡 Medium", value=existing_sev.get("medium", False))
with col4:
    sev_low = st.checkbox("🟢 Low", value=existing_sev.get("low", False))

if st.button("💾 Save Channels & Filters", type="primary"):
    channels = {
        "email": ch_email,
        "slack": ch_slack,
        "sms": ch_sms,
    }
    severity_filters = {
        "critical": sev_critical,
        "high": sev_high,
        "medium": sev_medium,
        "low": sev_low,
    }

    save_settings(
        username,
        bool(existing.get("email_enabled", False)),
        existing.get("email_address") or "",
        existing.get("smtp_server") or "",
        int(existing.get("smtp_port") or 587),
        channels,
        severity_filters,
    )

    st.success("✅ Channels and severity filters saved.")
    existing = load_settings(username) or {}
    if not isinstance(existing, dict):
        existing = {}

st.caption(
    "These settings are stored per user in PostgreSQL and can be used by your notification agents."
)
