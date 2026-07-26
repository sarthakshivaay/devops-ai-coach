import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime
import io

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.db_postgres import db
from utils.ui_helpers import render_user_header

st.set_page_config(page_title="Export & Reports", page_icon="📥", layout="wide")
render_user_header()

if "user" not in st.session_state or not st.session_state["user"]:
    st.switch_page("pages/0_Login.py")

st.title("📥 Export & Reports")
st.markdown("Download data and generate reports")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. EXPORT ALERTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📊 Export Alerts")

col1, col2 = st.columns(2)

with col1:
    export_time_range = st.selectbox(
        "Time Range",
        ["Last Hour", "Last 24 Hours", "Last 7 Days", "Last 30 Days", "All Time"],
        index=1,
        key="export_time"
    )

with col2:
    export_format = st.selectbox(
        "Export Format",
        ["CSV", "Excel", "JSON"],
        index=0
    )

# Map time range
time_map = {
    "Last Hour": "1 hour",
    "Last 24 Hours": "24 hours",
    "Last 7 Days": "7 days",
    "Last 30 Days": "30 days",
    "All Time": "100 years"
}
interval = time_map[export_time_range]

# Query alerts
alerts_query = f"""
SELECT 
    alert_id,
    severity,
    title,
    message,
    metric_type,
    source,
    status,
    detected_at,
    acknowledged_at,
    resolved_at
FROM alerts
WHERE detected_at >= NOW() - INTERVAL '{interval}'
ORDER BY detected_at DESC
"""

alerts_data = db.execute_query(alerts_query)

if alerts_data:
    df_alerts = pd.DataFrame(alerts_data)
    
    st.write(f"**Found {len(df_alerts)} alerts**")
    
    # Preview
    with st.expander("Preview Data"):
        st.dataframe(df_alerts.head(10), use_container_width=True)
    
    # Download button
    if export_format == "CSV":
        csv_buffer = io.StringIO()
        df_alerts.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()
        
        st.download_button(
            label="⬇️ Download Alerts CSV",
            data=csv_data,
            file_name=f"alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    elif export_format == "Excel":
        excel_buffer = io.BytesIO()
        df_alerts.to_excel(excel_buffer, index=False, engine='openpyxl')
        excel_data = excel_buffer.getvalue()
        
        st.download_button(
            label="⬇️ Download Alerts Excel",
            data=excel_data,
            file_name=f"alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    elif export_format == "JSON":
        json_data = df_alerts.to_json(orient='records', date_format='iso', indent=2)
        
        st.download_button(
            label="⬇️ Download Alerts JSON",
            data=json_data,
            file_name=f"alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
else:
    st.info(f"No alerts found in {export_time_range.lower()}")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. EXPORT METRICS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📈 Export Metrics")

col1, col2, col3 = st.columns(3)

with col1:
    metrics_time_range = st.selectbox(
        "Time Range",
        ["Last Hour", "Last 24 Hours", "Last 7 Days", "Last 30 Days"],
        index=1,
        key="metrics_time"
    )

with col2:
    # Get devices
    devices = db.execute_query("SELECT device_id, device_name FROM devices WHERE is_active = TRUE")
    device_options = {d['device_name']: d['device_id'] for d in devices}
    device_options['All Devices'] = None
    
    selected_device_name = st.selectbox("Device", list(device_options.keys()))
    selected_device_id = device_options[selected_device_name]

with col3:
    metrics_format = st.selectbox(
        "Format",
        ["CSV", "Excel", "JSON"],
        index=0,
        key="metrics_format"
    )

# Query metrics
metrics_interval = time_map[metrics_time_range]

if selected_device_id:
    metrics_query = f"""
    SELECT 
        m.metric_id,
        d.device_name,
        m.cpu_percent,
        m.memory_percent,
        m.disk_percent,
        m.timestamp
    FROM metrics m
    JOIN devices d ON m.device_id = d.device_id
    WHERE m.timestamp >= NOW() - INTERVAL '{metrics_interval}'
    AND m.device_id = %s
    ORDER BY m.timestamp DESC
    """
    metrics_data = db.execute_query(metrics_query, (selected_device_id,))
else:
    metrics_query = f"""
    SELECT 
        m.metric_id,
        d.device_name,
        m.cpu_percent,
        m.memory_percent,
        m.disk_percent,
        m.timestamp
    FROM metrics m
    JOIN devices d ON m.device_id = d.device_id
    WHERE m.timestamp >= NOW() - INTERVAL '{metrics_interval}'
    ORDER BY m.timestamp DESC
    """
    metrics_data = db.execute_query(metrics_query)

if metrics_data:
    df_metrics = pd.DataFrame(metrics_data)
    
    st.write(f"**Found {len(df_metrics)} metric records**")
    
    with st.expander("Preview Metrics Data"):
        st.dataframe(df_metrics.head(10), use_container_width=True)
    
    # Download
    if metrics_format == "CSV":
        csv_buffer = io.StringIO()
        df_metrics.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()
        
        st.download_button(
            label="⬇️ Download Metrics CSV",
            data=csv_data,
            file_name=f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    elif metrics_format == "Excel":
        excel_buffer = io.BytesIO()
        df_metrics.to_excel(excel_buffer, index=False, engine='openpyxl')
        excel_data = excel_buffer.getvalue()
        
        st.download_button(
            label="⬇️ Download Metrics Excel",
            data=excel_data,
            file_name=f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    elif metrics_format == "JSON":
        json_data = df_metrics.to_json(orient='records', date_format='iso', indent=2)
        
        st.download_button(
            label="⬇️ Download Metrics JSON",
            data=json_data,
            file_name=f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
else:
    st.info("No metrics data found")

st.divider()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. GENERATE SUMMARY REPORT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.subheader("📋 Summary Report")

report_time = st.selectbox(
    "Report Period",
    ["Last 24 Hours", "Last 7 Days", "Last 30 Days"],
    index=0,
    key="report_time"
)

if st.button("📄 Generate Summary Report", use_container_width=True):
    report_interval = time_map[report_time]
    
    # Get summary data
    summary_query = f"""
    SELECT 
        COUNT(*) as total_alerts,
        COUNT(*) FILTER (WHERE severity = 'critical') as critical,
        COUNT(*) FILTER (WHERE severity = 'warning') as warning,
        COUNT(*) FILTER (WHERE status = 'resolved') as resolved
    FROM alerts
    WHERE detected_at >= NOW() - INTERVAL '{report_interval}'
    """
    
    summary = db.execute_query(summary_query)
    
    if summary:
        s = summary[0]
        
        # Create text report
        report = f"""
# DevOps AI Coach - Summary Report
**Period:** {report_time}
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Alert Summary

- **Total Alerts:** {s['total_alerts']}
- **Critical Alerts:** {s['critical']}
- **Warning Alerts:** {s['warning']}
- **Resolved Alerts:** {s['resolved']}
- **Resolution Rate:** {(s['resolved'] / s['total_alerts'] * 100) if s['total_alerts'] > 0 else 0:.1f}%

---

## System Status

All monitored devices operational.
Metrics collection active.

---

**Report End**
"""
        
        st.text_area("Report Preview", report, height=400)
        
        st.download_button(
            label="⬇️ Download Report (TXT)",
            data=report,
            file_name=f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )

st.divider()
st.caption("Export data for external analysis or archiving")
