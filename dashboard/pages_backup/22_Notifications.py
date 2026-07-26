import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.email_notifier import email_notifier
from utils.db_postgres import db
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="Email Notifications", page_icon="📧", layout="wide")
render_user_header()

if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

st.title("📧 Email Notifications")
st.markdown("Configure email alerts and notification settings")

# Check if configured
is_configured = email_notifier.is_configured()

if is_configured:
    st.success("✅ Email notifications are configured and active")
else:
    st.warning("⚠️ Email notifications not configured yet")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. EMAIL CONFIGURATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("⚙️ SMTP Configuration")

with st.expander("📖 Quick Setup Guides", expanded=not is_configured):
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Gmail Setup:**")
        st.code("""
1. Enable 2-Factor Authentication
2. Create App Password:
   - Google Account → Security
   - App passwords → Mail
3. Use settings:
   - Server: smtp.gmail.com
   - Port: 587
   - Username: your@gmail.com
   - Password: (app password)
        """)
    
    with col2:
        st.write("**SendGrid Setup:**")
        st.code("""
1. Create SendGrid account
2. Create API Key
3. Use settings:
   - Server: smtp.sendgrid.net
   - Port: 587
   - Username: apikey
   - Password: (your API key)
        """)

st.markdown("---")

# Load existing settings
settings = email_notifier.settings

col1, col2 = st.columns(2)

with col1:
    smtp_server = st.text_input(
        "SMTP Server",
        value=settings.get('email_smtp_server', 'smtp.gmail.com'),
        help="e.g., smtp.gmail.com, smtp.sendgrid.net"
    )
    
    smtp_port = st.number_input(
        "SMTP Port",
        min_value=1,
        max_value=65535,
        value=int(settings.get('email_smtp_port', 587)),
        help="Common: 587 (TLS), 465 (SSL), 25 (Plain)"
    )
    
    smtp_user = st.text_input(
        "SMTP Username",
        value=settings.get('email_smtp_user', ''),
        help="Usually your email address"
    )

with col2:
    smtp_password = st.text_input(
        "SMTP Password",
        value=settings.get('email_smtp_password', ''),
        type="password",
        help="App password or API key"
    )
    
    from_email = st.text_input(
        "From Email Address",
        value=settings.get('email_from_address', ''),
        help="Email address alerts will be sent from"
    )
    
    from_name = st.text_input(
        "From Name",
        value=settings.get('email_from_name', 'DevOps AI Coach'),
        help="Sender name displayed in emails"
    )

enable_ssl = st.checkbox(
    "Enable SSL/TLS",
    value=settings.get('email_enable_ssl', 'true') == 'true',
    help="Recommended for security"
)

if st.button("💾 Save Email Configuration", use_container_width=True):
    if all([smtp_server, smtp_port, smtp_user, smtp_password, from_email]):
        email_notifier.save_settings(
            smtp_server=smtp_server,
            smtp_port=smtp_port,
            smtp_user=smtp_user,
            smtp_password=smtp_password,
            from_email=from_email,
            from_name=from_name,
            enable_ssl=enable_ssl
        )
        st.success("✅ Email configuration saved successfully!")
        st.rerun()
    else:
        st.error("❌ Please fill in all required fields")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. TEST EMAIL
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("✉️ Test Email")

if is_configured:
    test_email = st.text_input(
        "Test Email Address",
        value="",
        placeholder="your@email.com"
    )
    
    if st.button("📤 Send Test Email", use_container_width=True):
        if test_email:
            with st.spinner("Sending test email..."):
                success, message = email_notifier.send_test_email(test_email)
                if success:
                    st.success(f"✅ {message}")
                else:
                    st.error(f"❌ {message}")
        else:
            st.warning("Please enter an email address")
else:
    st.info("Configure email settings first to send test emails")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. ALERT NOTIFICATIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("🚨 Alert Notifications")

if is_configured:
    # Get recent alerts
    alerts_query = """
    SELECT alert_id, severity, title, detected_at, status
    FROM alerts
    ORDER BY detected_at DESC
    LIMIT 10
    """
    alerts = db.execute_query(alerts_query)
    
    if alerts:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            selected_alert = st.selectbox(
                "Select Alert to Send",
                options=[f"#{a['alert_id']} - {a['title']} ({a['severity']})" for a in alerts],
                index=0
            )
            
            # Extract alert_id
            alert_id = int(selected_alert.split('#')[1].split(' -')[0])
        
        with col2:
            recipient_emails = st.text_area(
                "Recipient Emails (one per line)",
                height=100,
                placeholder="admin@example.com\nops@example.com"
            )
        
        if st.button("📧 Send Alert Email", use_container_width=True):
            if recipient_emails:
                emails = [e.strip() for e in recipient_emails.split('\n') if e.strip()]
                with st.spinner("Sending alert email..."):
                    success, message = email_notifier.send_alert_email(alert_id, emails)
                    if success:
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")
            else:
                st.warning("Please enter at least one email address")
    else:
        st.info("No alerts available to send")
else:
    st.info("Configure email settings first to send alert notifications")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4. DAILY DIGEST
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📊 Daily Digest")

if is_configured:
    st.write("**Preview of daily digest content:**")
    
    # Show what would be in digest
    stats_query = """
    SELECT 
        COUNT(*) as total_alerts,
        COUNT(*) FILTER (WHERE severity = 'critical') as critical,
        COUNT(*) FILTER (WHERE severity = 'warning') as warning
    FROM alerts
    WHERE detected_at >= NOW() - INTERVAL '24 hours'
    """
    stats = db.execute_query(stats_query)
    
    if stats:
        s = stats[0]
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Alerts (24h)", s['total_alerts'])
        with col2:
            st.metric("Critical", s['critical'])
        with col3:
            st.metric("Warnings", s['warning'])
    
    st.markdown("---")
    
    digest_emails = st.text_area(
        "Digest Recipients (one per line)",
        height=100,
        placeholder="admin@example.com\nmanager@example.com"
    )
    
    if st.button("📬 Send Daily Digest Now", use_container_width=True):
        if digest_emails:
            emails = [e.strip() for e in digest_emails.split('\n') if e.strip()]
            with st.spinner("Generating and sending daily digest..."):
                success, message = email_notifier.send_daily_digest(emails)
                if success:
                    st.success(f"✅ {message}")
                else:
                    st.error(f"❌ {message}")
        else:
            st.warning("Please enter at least one email address")
else:
    st.info("Configure email settings first to send daily digests")

st.divider()
st.caption("Email notifications powered by SMTP")
