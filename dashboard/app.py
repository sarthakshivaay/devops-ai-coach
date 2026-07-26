"""
DevOps AI Coach - Main Dashboard
"""

import streamlit as st
from pathlib import Path
import sys

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Import session handler
from utils.session_handler import initialize_session, is_logged_in
from utils.ui_helpers import render_user_header

# Configure page
st.set_page_config(
    page_title="DevOps AI Coach",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session
initialize_session()

# Render user header in sidebar
render_user_header()

# Check if logged in
if not is_logged_in():
    st.warning("⚠️ Please login to access the dashboard")
    st.info("👉 Click 'Go to Login' in the sidebar")
    st.stop()

# Main content
st.title("🚀 DevOps AI Coach Dashboard")
st.write("---")

st.header("Welcome to DevOps AI Coach!")

st.write("""
### 📊 Comprehensive Monitoring & Analytics

This dashboard provides real-time monitoring and analytics for your infrastructure.

### 🎯 Available Features:

**📈 Monitoring**
- **Overview** – High-level dashboard with key metrics
- **Devices** – View and manage registered devices
- **Live Metrics** – Real-time system performance
- **Multi-Device Monitor** – Track multiple devices simultaneously

**🔔 Alerting & Analysis**
- **Alerts** – View and manage system alerts
- **Anomalies** – Detect unusual patterns
- **Analytics** – Deep-dive into metrics data
- **AI Insights** – AI-powered predictions and recommendations

**⚙️ Management**
- **Admin Panel** – User and system management (admin only)
- **Notifications** – Configure alert notifications
- **Export Reports** – Generate and download reports

### 🚀 Getting Started:

1. **Select a page** from the sidebar navigation
2. **Explore your metrics** with interactive charts
3. **Set up alerts** to monitor critical thresholds
4. **Review AI insights** for optimization recommendations

---

### 📍 Quick Stats:

Check the sidebar for real-time statistics and navigation.
""")

# Display user info
username = st.session_state.get("username", "Unknown")
role = st.session_state.get("user_role", "viewer")

col1, col2, col3 = st.columns(3)

with col1:
    st.info(f"""
    **👤 Logged in as:**  
    {username}
    """)

with col2:
    st.info(f"""
    **🔑 Role:**  
    {role.title()}
    """)

with col3:
    st.info("""
    **📊 Status:**  
    System Active
    """)

st.success("✅ Dashboard is ready! Use the sidebar to navigate to different pages.")
