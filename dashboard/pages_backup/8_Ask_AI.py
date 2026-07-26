from auth.decorators import login_required, get_current_user
import streamlit as st

login_required()
user = get_current_user()

# --- ORIGINAL CONTENT BELOW ---
import streamlit as st
import pandas as pd
import sqlite3
import sys
from pathlib import Path

# Add parent to path for agent imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

DB_PATH = "/Users/sarthaktyagi/devops-ai-coach-mac/data/metrics_mac.db"

@st.cache_resource
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

@st.cache_resource
def get_llm_client():
    """Load LLM client - will be None if GROQ_API_KEY not set"""
    try:
        from agent.insights_generator import InsightsGenerator
        insights = InsightsGenerator()
        return insights
    except Exception as e:
        st.warning(f"Could not load LLM: {str(e)}")
        return None

st.set_page_config(page_title="Ask AI", layout="wide")
st.title("🤖 Ask AI Coach")

conn = get_connection()
insights_gen = get_llm_client()

# Check LLM availability
if insights_gen is None or not insights_gen.llm.is_available():
    st.error("❌ LLM Not Configured")
    st.info("""
    To enable AI features, you need to:
    
    1. Get a free API key from Groq: https://console.groq.com
    2. Set it in your environment:
       ```bash
       export GROQ_API_KEY="your_key_here"
       ```
    3. Restart the dashboard
    """)
else:
    st.success("✅ LLM Connected & Ready")

st.divider()

# ============================================================================
# 1. QUICK INSIGHTS
# ============================================================================
st.subheader("💡 Quick System Insights")

col1, col2 = st.columns(2)

with col1:
    if st.button("📊 Generate System Summary"):
        if insights_gen and insights_gen.llm.is_available():
            with st.spinner("🤔 Analyzing system..."):
                summary = insights_gen.generate_system_summary(hours=1)
                st.success(summary)
        else:
            st.warning("LLM not available")

with col2:
    if st.button("📈 24-Hour Analysis"):
        if insights_gen and insights_gen.llm.is_available():
            with st.spinner("🤔 Analyzing last 24 hours..."):
                summary = insights_gen.generate_system_summary(hours=24)
                st.success(summary)
        else:
            st.warning("LLM not available")

st.divider()

# ============================================================================
# 2. INTERACTIVE Q&A
# ============================================================================
st.subheader("❓ Ask Questions About Your System")

if insights_gen and insights_gen.llm.is_available():
    question = st.text_input(
        "What would you like to know?",
        placeholder="e.g., Why is memory usage high? What's consuming the most CPU?",
        key="ai_question"
    )
    
    if question:
        with st.spinner("🤔 Thinking..."):
            answer = insights_gen.answer_question(question)
            st.success(answer)
else:
    st.warning("⚠️ LLM not available. Set GROQ_API_KEY to enable.")

st.divider()

# ============================================================================
# 3. PREDEFINED QUESTIONS
# ============================================================================
st.subheader("🎯 Common Questions")

questions = [
    "What is the current system health status?",
    "What processes are consuming the most resources?",
    "Are there any anomalies I should be aware of?",
    "What are the cost optimization recommendations?",
    "Is the system performance improving or degrading?",
]

for q in questions:
    if st.button(f"❓ {q}", key=f"q_{questions.index(q)}"):
        if insights_gen and insights_gen.llm.is_available():
            with st.spinner("🤔 Analyzing..."):
                answer = insights_gen.answer_question(q)
                st.info(answer)
        else:
            st.warning("LLM not available")

st.divider()

# ============================================================================
# 4. SYSTEM CONTEXT (shown to LLM)
# ============================================================================
st.subheader("📋 System Context (Sent to AI)")

with st.expander("Current Metrics"):
    metrics = pd.read_sql_query(
        "SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 1",
        conn
    )
    if not metrics.empty:
        st.dataframe(metrics, use_container_width=True, hide_index=True)
    else:
        st.info("No metrics")

with st.expander("Latest Anomalies"):
    anomalies = pd.read_sql_query(
        "SELECT timestamp, device_name, anomaly_type, severity, description FROM anomalies ORDER BY timestamp DESC LIMIT 5",
        conn
    )
    if not anomalies.empty:
        st.dataframe(anomalies, use_container_width=True, hide_index=True)
    else:
        st.success("No anomalies")

with st.expander("Performance Score"):
    scores = pd.read_sql_query(
        "SELECT * FROM performance_scores ORDER BY timestamp DESC LIMIT 1",
        conn
    )
    if not scores.empty:
        st.dataframe(scores, use_container_width=True, hide_index=True)
    else:
        st.info("No scores")

with st.expander("Cost Analysis"):
    costs = pd.read_sql_query(
        "SELECT timestamp, device_name, estimated_hourly_usd, estimated_daily_usd, main_consumer_process FROM cost_analysis ORDER BY timestamp DESC LIMIT 1",
        conn
    )
    if not costs.empty:
        st.dataframe(costs, use_container_width=True, hide_index=True)
    else:
        st.info("No cost data")
