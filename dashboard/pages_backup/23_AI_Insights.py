import streamlit as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.groq_analyzer import groq_analyzer
from utils.db_postgres import db
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="AI Insights", page_icon="🤖", layout="wide")
render_user_header()

if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

st.title("🤖 AI Insights & Predictions")
st.markdown("Powered by Groq AI - Intelligent system analysis and recommendations")

if not groq_analyzer.is_available():
    st.error("⚠️ Groq API not configured. Set GROQ_API_KEY in .env file")
    st.stop()

st.success("✅ Groq AI is connected and ready")

# Create tabs for different analyses
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Alert Analysis",
    "🔮 Anomaly Prediction",
    "🔍 Root Cause",
    "💡 Optimization",
    "💬 Ask AI"
])

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 1: ALERT ANALYSIS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab1:
    st.subheader("📊 Alert Pattern Analysis")
    st.write("AI analyzes recent alerts to identify patterns and trends")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        time_period = st.selectbox(
            "Analyze period",
            options=[
                ("Last 6 hours", 6),
                ("Last 24 hours", 24),
                ("Last 7 days", 168),
                ("Last 30 days", 720)
            ],
            format_func=lambda x: x[0]
        )
    
    with col2:
        if st.button("🔍 Analyze Alerts", use_container_width=True):
            with st.spinner("🤖 AI analyzing alerts..."):
                result = groq_analyzer.analyze_alerts(hours=time_period[1])
                
                if result['status'] == 'success':
                    st.success(f"✅ Analysis complete ({result.get('alert_count', 0)} alerts)")
                    st.markdown(result['insights'])
                else:
                    st.error(f"❌ {result['message']}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 2: ANOMALY PREDICTION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab2:
    st.subheader("🔮 System Anomaly Prediction")
    st.write("Predicts potential system issues before they occur")
    
    devices_query = "SELECT device_id, device_name FROM devices WHERE is_active = TRUE"
    devices = db.execute_query(devices_query)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if devices:
            device_options = {f"{d['device_name']} (ID: {d['device_id']})" : d['device_id'] for d in devices}
            device_options['All Devices'] = None
            selected = st.selectbox("Select device", list(device_options.keys()))
            device_id = device_options[selected]
        else:
            st.info("No devices available")
            device_id = None
    
    with col2:
        if st.button("🎯 Predict Anomalies", use_container_width=True):
            with st.spinner("🤖 AI predicting anomalies..."):
                result = groq_analyzer.predict_anomalies(device_id=device_id)
                
                if result['status'] == 'success':
                    st.success(f"✅ Prediction ready ({result.get('metrics_analyzed', 0)} metrics)")
                    st.markdown(result['prediction'])
                else:
                    st.error(f"❌ {result['message']}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 3: ROOT CAUSE ANALYSIS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab3:
    st.subheader("🔍 Root Cause Analysis")
    st.write("Deep analysis of specific alerts to find root causes")
    
    # Get recent alerts
    alerts_query = """
    SELECT alert_id, severity, title, detected_at
    FROM alerts
    ORDER BY detected_at DESC
    LIMIT 20
    """
    alerts = db.execute_query(alerts_query)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if alerts:
            alert_options = {f"#{a['alert_id']} - {a['title']} ({a['severity']})" : a['alert_id'] for a in alerts}
            selected_alert = st.selectbox("Select alert", list(alert_options.keys()))
            alert_id = alert_options[selected_alert]
        else:
            st.info("No recent alerts")
            alert_id = None
    
    with col2:
        if alert_id and st.button("🔎 Analyze Root Cause", use_container_width=True):
            with st.spinner("🤖 AI analyzing root cause..."):
                result = groq_analyzer.root_cause_analysis(alert_id=alert_id)
                
                if result['status'] == 'success':
                    st.success("✅ Analysis complete")
                    st.markdown(result['analysis'])
                else:
                    st.error(f"❌ {result['message']}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 4: OPTIMIZATION RECOMMENDATIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab4:
    st.subheader("💡 Optimization Recommendations")
    st.write("AI-powered suggestions for improving system efficiency")
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        if st.button("💭 Get Recommendations", use_container_width=True):
            with st.spinner("🤖 AI analyzing system..."):
                result = groq_analyzer.optimization_recommendations()
                
                if result['status'] == 'success':
                    st.success("✅ Recommendations ready")
                    st.markdown(result['recommendations'])
                else:
                    st.error(f"❌ {result['message']}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 5: ASK AI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab5:
    st.subheader("💬 Ask DevOps AI")
    st.write("Ask any question about your infrastructure")
    
    question = st.text_area(
        "Your question",
        placeholder="e.g., 'Why are we getting high CPU alerts?' or 'What should we do about memory usage?'",
        height=100
    )
    
    context = st.text_area(
        "Additional context (optional)",
        placeholder="e.g., 'We recently deployed a new service' or 'This started happening yesterday'",
        height=80
    )
    
    if st.button("🚀 Ask AI", use_container_width=True):
        if question:
            with st.spinner("🤖 AI thinking..."):
                result = groq_analyzer.chat(question=question, context=context)
                
                if result['status'] == 'success':
                    st.success("✅ Response ready")
                    st.markdown(result['answer'])
                else:
                    st.error(f"❌ {result['message']}")
        else:
            st.warning("Please ask a question")

st.divider()
st.caption("🤖 Powered by Groq Mixtral AI - Fast and Intelligent Infrastructure Analysis")
