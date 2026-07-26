"""
Ask AI - Chat-style assistant for DevOps
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.session_handler import require_login
from utils.db_postgres import db
from utils.config import GROQ_API_KEY
from utils.groq_analyzer import groq_analyzer

st.set_page_config(page_title="Ask AI", page_icon="💬", layout="wide")

require_login()

st.title("💬 Ask AI")
st.caption("Chat with an AI assistant that knows about your devices, metrics, and alerts.")

if not GROQ_API_KEY or not groq_analyzer.is_available():
    st.warning("⚠️ Groq API not configured or client not available. Set GROQ_API_KEY in .env and restart the app.")
    st.stop()

if "ask_ai_history" not in st.session_state:
    st.session_state["ask_ai_history"] = []

def get_context_snippet():
    try:
        query = """
            SELECT 
                m.timestamp,
                d.device_name,
                m.cpu_percent,
                m.memory_percent,
                m.disk_percent
            FROM metrics m
            JOIN devices d ON m.device_id = d.device_id
            WHERE m.timestamp >= NOW() - INTERVAL '1 hour'
            ORDER BY m.timestamp DESC
            LIMIT 50
        """
        rows = db.execute_query(query)
        if not rows:
            return "No recent metrics available."
        df = pd.DataFrame(rows)
        lines = []
        for _, row in df.iterrows():
            lines.append(
                f"[{row['timestamp']}] {row['device_name']}: "
                f"cpu={float(row['cpu_percent']):.1f}%, "
                f"mem={float(row['memory_percent']):.1f}%, "
                f"disk={float(row['disk_percent']):.1f}%"
            )
        return "Recent metrics (up to 50 rows):\n" + "\n".join(lines)
    except Exception as e:
        return f"Error loading metrics context: {e}"

for msg in st.session_state["ask_ai_history"]:
    align = "flex-start" if msg["role"] == "user" else "flex-end"
    bg = "#1f2937" if msg["role"] == "assistant" else "#111827"
    who = "You" if msg["role"] == "user" else "AI"
    st.markdown(
        f"""
        <div style="display:flex; justify-content:{align}; margin-bottom:8px;">
          <div style="background:{bg}; padding:8px 12px; border-radius:8px; max-width:70%;">
            <b>{who}:</b> {msg['content']}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("---")

prompt = st.text_area(
    "Ask a question about your infrastructure",
    placeholder="e.g. Which devices have alerts right now?",
    height=100,
)

col1, col2 = st.columns([3, 1])
with col1:
    use_context = st.checkbox("Include last 1h metrics context", value=True)
with col2:
    clear = st.button("🧹 Clear chat", use_container_width=True)

if clear:
    st.session_state["ask_ai_history"] = []
    st.experimental_rerun()

if st.button("Ask AI", type="primary", use_container_width=True) and prompt:
    st.session_state["ask_ai_history"].append({"role": "user", "content": prompt})

    with st.spinner("Thinking with Groq..."):
        context = get_context_snippet() if use_context else "Context disabled."

        result = groq_analyzer.chat(question=prompt, context=context)

        if result.get("status") != "success":
            answer = f"Error from AI: {result.get('message')}"
        else:
            answer = result.get("answer", "")

        st.session_state["ask_ai_history"].append({"role": "assistant", "content": answer})
        st.experimental_rerun()
