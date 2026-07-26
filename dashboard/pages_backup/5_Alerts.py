import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.db_postgres import db
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="Alerts Dashboard", page_icon="🚨", layout="wide")

render_user_header()

# Auth check
if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

current_user = st.session_state["user"]
user_id = current_user.get("user_id")

st.title("🚨 Alerts Dashboard")
st.markdown("Real-time monitoring and management of system alerts")

# Auto-refresh
auto_refresh = st.checkbox("Auto-refresh (10s)", value=False)
if auto_refresh:
    import time
    time.sleep(10)
    st.rerun()

# Stats section
col1, col2, col3, col4, col5 = st.columns(5)

stats_query = """
SELECT 
    COUNT(*) as total_alerts,
    COUNT(*) FILTER (WHERE severity = 'critical') as critical,
    COUNT(*) FILTER (WHERE severity = 'high') as high,
    COUNT(*) FILTER (WHERE severity = 'warning') as warning,
    COUNT(*) FILTER (WHERE status = 'active') as active_alerts,
    COUNT(*) FILTER (WHERE detected_at >= NOW() - INTERVAL '1 hour') as last_hour
FROM alerts
"""
stats = db.execute_query(stats_query)[0]

with col1:
    st.metric("Total Alerts", stats['total_alerts'], 
             delta=f"+{stats['last_hour']} last hour")

with col2:
    st.metric("🔴 Critical", stats['critical'], delta="High Priority")

with col3:
    st.metric("🟠 High", stats['high'], delta="Medium Priority")

with col4:
    st.metric("🟡 Warning", stats['warning'], delta="Low Priority")

with col5:
    st.metric("Active", stats['active_alerts'], delta="Needs Action")

st.divider()

# Filters
st.subheader("🔍 Filter Alerts")
filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

with filter_col1:
    severity_filter = st.selectbox(
        "Severity",
        options=["All", "critical", "high", "warning", "info"],
        key="severity_filter"
    )

with filter_col2:
    status_filter = st.selectbox(
        "Status",
        options=["All", "active", "acknowledged", "resolved"],
        key="status_filter"
    )

with filter_col3:
    time_filter = st.selectbox(
        "Time Range",
        options=["All Time", "Last Hour", "Last 24h", "Last 7 days"],
        key="time_filter"
    )

with filter_col4:
    limit = st.number_input(
        "Show Records",
        min_value=10,
        max_value=200,
        value=50,
        step=10
    )

# Build query
query = "SELECT * FROM alerts WHERE 1=1"
params = []

if severity_filter != "All":
    query += " AND severity = %s"
    params.append(severity_filter)

if status_filter != "All":
    query += " AND status = %s"
    params.append(status_filter)

if time_filter != "All Time":
    time_mapping = {
        "Last Hour": "1 hour",
        "Last 24h": "24 hours",
        "Last 7 days": "7 days"
    }
    query += f" AND detected_at >= NOW() - INTERVAL '{time_mapping[time_filter]}'"

query += " ORDER BY detected_at DESC LIMIT %s"
params.append(limit)

# Fetch alerts
alerts = db.execute_query(query, params)

st.divider()

# Bulk actions
if alerts:
    col_bulk1, col_bulk2, col_bulk3 = st.columns([1, 1, 4])
    
    with col_bulk1:
        if st.button("✅ Acknowledge Selected", use_container_width=True):
            selected = st.session_state.get("selected_alerts", [])
            if selected:
                ack_query = """
                UPDATE alerts 
                SET status = 'acknowledged', 
                    acknowledged_at = NOW(),
                    acknowledged_by = %s
                WHERE alert_id = ANY(%s) AND status = 'active'
                """
                count = db.execute_update(ack_query, (user_id, selected))
                st.success(f"✅ Acknowledged {count} alerts")
                st.rerun()
            else:
                st.warning("No alerts selected")
    
    with col_bulk2:
        if st.button("🔒 Resolve Selected", use_container_width=True):
            selected = st.session_state.get("selected_alerts", [])
            if selected:
                resolve_query = """
                UPDATE alerts 
                SET status = 'resolved', 
                    resolved_at = NOW()
                WHERE alert_id = ANY(%s) AND status != 'resolved'
                """
                count = db.execute_update(resolve_query, (selected,))
                st.success(f"🔒 Resolved {count} alerts")
                st.rerun()
            else:
                st.warning("No alerts selected")

st.subheader(f"📋 Alerts ({len(alerts)} records)")

if alerts:
    # Initialize selected alerts
    if "selected_alerts" not in st.session_state:
        st.session_state["selected_alerts"] = []
    
    # Display alerts with action buttons
    for alert in alerts:
        with st.container():
            col_check, col_info, col_actions = st.columns([0.5, 8, 1.5])
            
            with col_check:
                checked = st.checkbox(
                    "Select",
                    key=f"check_{alert['alert_id']}",
                    label_visibility="collapsed"
                )
                if checked and alert['alert_id'] not in st.session_state["selected_alerts"]:
                    st.session_state["selected_alerts"].append(alert['alert_id'])
                elif not checked and alert['alert_id'] in st.session_state["selected_alerts"]:
                    st.session_state["selected_alerts"].remove(alert['alert_id'])
            
            with col_info:
                # Severity emoji
                severity_emoji = {
                    'critical': '🔴',
                    'high': '🟠',
                    'warning': '🟡',
                    'info': '🔵'
                }
                emoji = severity_emoji.get(alert['severity'], '⚪')
                
                # Status badge
                status_color = {
                    'active': '🟢',
                    'acknowledged': '🟡',
                    'resolved': '⚪'
                }
                status_badge = status_color.get(alert['status'], '⚪')
                
                st.markdown(f"""
                **{emoji} {alert['title']}** {status_badge} *{alert['status']}*  
                {alert['message']}  
                *Detected: {alert['detected_at'].strftime('%Y-%m-%d %H:%M:%S') if alert['detected_at'] else 'N/A'}*
                """)
            
            with col_actions:
                action_col1, action_col2 = st.columns(2)
                
                with action_col1:
                    if alert['status'] == 'active':
                        if st.button("✅", key=f"ack_{alert['alert_id']}", help="Acknowledge"):
                            ack_query = """
                            UPDATE alerts 
                            SET status = 'acknowledged', 
                                acknowledged_at = NOW(),
                                acknowledged_by = %s
                            WHERE alert_id = %s
                            """
                            db.execute_update(ack_query, (user_id, alert['alert_id']))
                            st.success("Alert acknowledged!")
                            st.rerun()
                
                with action_col2:
                    if alert['status'] != 'resolved':
                        if st.button("🔒", key=f"resolve_{alert['alert_id']}", help="Resolve"):
                            resolve_query = """
                            UPDATE alerts 
                            SET status = 'resolved', 
                                resolved_at = NOW()
                            WHERE alert_id = %s
                            """
                            db.execute_update(resolve_query, (alert['alert_id'],))
                            st.success("Alert resolved!")
                            st.rerun()
            
            # Expandable details
            with st.expander(f"🔍 View Details - Alert #{alert['alert_id']}"):
                detail_col1, detail_col2 = st.columns(2)
                
                with detail_col1:
                    st.write("**Alert Information:**")
                    st.write(f"- **Alert ID:** {alert['alert_id']}")
                    st.write(f"- **Source:** {alert.get('source', 'N/A')}")
                    st.write(f"- **Metric Type:** {alert.get('metric_type', 'N/A')}")
                    st.write(f"- **Severity:** {alert['severity']}")
                    st.write(f"- **Status:** {alert['status']}")
                
                with detail_col2:
                    st.write("**Timeline:**")
                    st.write(f"- **Detected:** {alert['detected_at']}")
                    if alert.get('acknowledged_at'):
                        st.write(f"- **Acknowledged:** {alert['acknowledged_at']}")
                    if alert.get('resolved_at'):
                        st.write(f"- **Resolved:** {alert['resolved_at']}")
                
                # Show context if exists
                if alert.get('context'):
                    st.write("**Context Data:**")
                    st.json(alert['context'])
        
        st.divider()
    
    # Visualizations
    st.subheader("📊 Alert Analytics")
    
    df = pd.DataFrame(alerts)
    
    viz_col1, viz_col2 = st.columns(2)
    
    with viz_col1:
        severity_counts = df['severity'].value_counts()
        st.bar_chart(severity_counts)
        st.caption("Alerts by Severity")
    
    with viz_col2:
        status_counts = df['status'].value_counts()
        st.bar_chart(status_counts)
        st.caption("Alerts by Status")

else:
    st.info("No alerts found with the selected filters.")

st.divider()
st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | User: {current_user.get('username', 'Unknown')}")
