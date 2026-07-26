import streamlit as st

st.set_page_config(
    page_title="DevOps AI Coach",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 DevOps AI Coach v5.0")
st.markdown("### Production-Ready Multi-Device Monitoring System")

st.markdown("""
Welcome to your intelligent DevOps monitoring platform!

## 🎯 Available Dashboards

### 📊 Main Dashboard
- Real-time CPU, memory, disk, and network monitoring
- AI-powered anomaly detection
- Performance scoring and predictions
- Cost analysis

### 🚨 Admin Alerts
- Comprehensive alerts management
- Filter by severity, device, and time
- Real-time alert statistics
- Visual analytics and trends

## 🚀 Quick Stats
""")

# Show quick stats
col1, col2, col3 = st.columns(3)

with col1:
    st.info("**Status:** ✅ Online")

with col2:
    st.info("**AI Features:** ✅ Enabled")

with col3:
    st.info("**Auto-Remediation:** ⚠️ DRY RUN")

st.divider()

st.markdown("""
## 📖 How to Use

1. **Navigate** using the sidebar to access different dashboards
2. **Monitor** real-time metrics on the Main Dashboard
3. **Manage** alerts and anomalies in the Admin Alerts panel
4. **Configure** alert channels in settings (coming soon)

---

*Built with ❤️ by Sarthak | Powered by AI*
""")
