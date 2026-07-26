"""
DevOps AI Coach - Enhanced Dashboard v4.0 (Complete)
All features: Monitoring, Performance Score, Predictions, Reports, Alerts
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import sqlite3
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))
from agent.insights_generator import InsightsGenerator
from agent.performance_scorer import PerformanceScorer
from agent.predictor import ResourcePredictor
from agent.report_generator import ReportGenerator

st.set_page_config(
    page_title="DevOps AI Coach v4.0",
    page_icon="🤖",
    layout="wide",
)

@st.cache_resource
def get_db_connection():
    return sqlite3.connect("./data/metrics_mac.db", check_same_thread=False)

@st.cache_resource
def get_insights_generator():
    return InsightsGenerator()

@st.cache_resource
def get_performance_scorer():
    return PerformanceScorer()

@st.cache_resource
def get_predictor():
    return ResourcePredictor()

@st.cache_resource
def get_report_generator():
    return ReportGenerator()

# Query functions
def query_system_metrics(hours: int = 1) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM system_metrics 
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_process_data(hours: int = 1) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM process_data 
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp DESC
        LIMIT 100
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_cost_data(hours: int = 1) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM cost_analysis 
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['breakdown'] = df['breakdown'].apply(lambda x: json.loads(x) if x else {})
    return df

def query_anomalies(hours: int = 24) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM anomalies
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp DESC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_performance_scores(hours: int = 24) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM performance_scores
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp DESC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_predictions(hours: int = 24) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM predictions
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp DESC
        LIMIT 50
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_network_io(hours: int = 1) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM network_io
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_battery(hours: int = 24) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM battery_status
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def query_disk_io(hours: int = 1) -> pd.DataFrame:
    conn = get_db_connection()
    query = f"""
        SELECT * FROM disk_io
        WHERE timestamp > datetime('now', '-{hours} hours')
        ORDER BY timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def get_latest_metrics():
    conn = get_db_connection()
    query = "SELECT * FROM system_metrics ORDER BY timestamp DESC LIMIT 1"
    result = pd.read_sql_query(query, conn)
    return result.iloc[0] if not result.empty else None

def get_latest_battery():
    conn = get_db_connection()
    try:
        query = "SELECT * FROM battery_status ORDER BY timestamp DESC LIMIT 1"
        result = pd.read_sql_query(query, conn)
        return result.iloc[0] if not result.empty else None
    except:
        return None

def render_header():
    col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
    with col1:
        st.title("🤖 DevOps AI Coach v4.0")
        st.markdown("*Complete AI-powered monitoring platform*")
    with col2:
        latest = get_latest_metrics()
        if latest is not None:
            st.metric("Last Update", pd.to_datetime(latest['timestamp']).strftime("%H:%M:%S"))
    with col3:
        insights_gen = get_insights_generator()
        status = "🟢 Online" if insights_gen.llm.is_available() else "🔴 Offline"
        st.metric("AI Status", status)
    with col4:
        battery = get_latest_battery()
        if battery is not None:
            st.metric("🔋 Battery", f"{battery['percent']:.0f}%")
        else:
            st.metric("🖥️", "Desktop")
    with col5:
        # Performance score badge
        scores_df = query_performance_scores(hours=1)
        if not scores_df.empty:
            latest_score = scores_df.iloc[0]
            st.metric("📊 Score", f"{latest_score['overall_score']:.0f}/100", 
                     delta=latest_score['grade'])

def render_metrics_cards():
    latest = get_latest_metrics()
    if latest is None:
        st.warning("⏳ No data yet. Run: `python agent/agent.py once`")
        return
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("💻 CPU", f"{latest['cpu_percent']:.1f}%")
    with col2:
        st.metric("📦 Memory", f"{latest['memory_percent']:.1f}%")
    with col3:
        st.metric("💾 Disk", f"{latest['disk_percent']:.1f}%")
    with col4:
        st.metric("📶 Load", f"{latest['load_avg_1min']:.2f}")
    with col5:
        battery = get_latest_battery()
        if battery is not None:
            icon = "🔌" if battery['power_plugged'] else "🔋"
            st.metric(icon, f"{battery['percent']:.0f}%")
        else:
            st.metric("🖥️", "Desktop")

def render_performance_score_section():
    """NEW: Performance Score Section"""
    st.subheader("🏆 System Performance Score")
    
    scores_df = query_performance_scores(hours=24)
    
    if scores_df.empty:
        st.info("No performance scores yet. Run: `python agent/agent.py score`")
        return
    
    latest_score = scores_df.iloc[0]
    
    # Score display
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        # Big score display
        score_val = latest_score['overall_score']
        grade = latest_score['grade']
        
        # Color based on grade
        if score_val >= 90:
            color = "#00FF00"
        elif score_val >= 80:
            color = "#90EE90"
        elif score_val >= 70:
            color = "#FFFF00"
        else:
            color = "#FF6B6B"
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = score_val,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"Grade: {grade}"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 60], 'color': "lightgray"},
                    {'range': [60, 75], 'color': "gray"},
                    {'range': [75, 90], 'color': "lightblue"},
                    {'range': [90, 100], 'color': "lightgreen"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig.update_layout(height=300, template='plotly_dark')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.metric("CPU Score", f"{latest_score['cpu_score']:.0f}/100")
        st.metric("Memory Score", f"{latest_score['memory_score']:.0f}/100")
        st.metric("Disk Score", f"{latest_score['disk_score']:.0f}/100")
    
    with col3:
        st.metric("Network Score", f"{latest_score['network_score']:.0f}/100")
        st.metric("Stability Score", f"{latest_score['stability_score']:.0f}/100")
        st.metric("Timestamp", pd.to_datetime(latest_score['timestamp']).strftime("%H:%M"))
    
    # Recommendations
    if latest_score['recommendations']:
        st.info(f"💡 **Recommendations:** {latest_score['recommendations']}")
    
    # Score history
    if len(scores_df) > 1:
        st.subheader("Score History")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=scores_df['timestamp'],
            y=scores_df['overall_score'],
            fill='tozeroy',
            line=dict(color='#00D9FF', width=3),
            name='Overall Score'
        ))
        fig.update_layout(
            yaxis_range=[0, 100],
            height=250,
            template='plotly_dark',
            yaxis_title="Score"
        )
        st.plotly_chart(fig, use_container_width=True)

def render_predictions_section():
    """NEW: Predictions Section"""
    st.subheader("🔮 Resource Usage Predictions")
    
    predictions_df = query_predictions(hours=24)
    
    if predictions_df.empty:
        st.info("No predictions yet. Run: `python agent/agent.py predict`")
        return
    
    # Get latest predictions for each metric
    latest_predictions = predictions_df.groupby('metric_name').first().reset_index()
    
    col1, col2, col3 = st.columns(3)
    
    for idx, pred in latest_predictions.iterrows():
        col = [col1, col2, col3][idx % 3]
        
        with col:
            metric_name = pred['metric_name'].replace('_', ' ').title()
            current = pred['current_value']
            predicted = pred['predicted_value']
            change = predicted - current
            confidence = pred['confidence'] * 100
            
            # Determine arrow
            if change > 0:
                arrow = "📈"
                delta_color = "off"
            elif change < 0:
                arrow = "📉"
                delta_color = "inverse"
            else:
                arrow = "➡️"
                delta_color = "off"
            
            st.metric(
                f"{arrow} {metric_name}",
                f"{predicted:.1f}",
                f"{change:+.1f} from {current:.1f}",
                delta_color=delta_color
            )
            st.caption(f"Confidence: {confidence:.0f}% | Next 60 min")
    
    # Prediction chart
    if not predictions_df.empty:
        st.subheader("Prediction Trends")
        
        fig = go.Figure()
        
        for metric in predictions_df['metric_name'].unique():
            metric_data = predictions_df[predictions_df['metric_name'] == metric]
            
            fig.add_trace(go.Scatter(
                x=metric_data['timestamp'],
                y=metric_data['predicted_value'],
                name=metric.replace('_', ' ').title(),
                mode='lines+markers'
            ))
        
        fig.update_layout(
            height=300,
            template='plotly_dark',
            yaxis_title="Predicted Value"
        )
        st.plotly_chart(fig, use_container_width=True)

def render_reports_section():
    """NEW: Reports & Export Section"""
    st.subheader("📊 Reports & Export")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        Generate comprehensive system reports in multiple formats:
        - **TXT**: Human-readable summary report
        - **JSON**: API-ready structured data
        - **CSV**: Excel-compatible exports (4 files)
        """)
    
    with col2:
        report_hours = st.selectbox("Report Period", [1, 6, 12, 24], index=3, key="report_hours")
        
        if st.button("📥 Generate Reports", type="primary", use_container_width=True):
            with st.spinner("Generating reports..."):
                report_gen = get_report_generator()
                
                # Generate reports
                summary = report_gen.generate_summary_report(hours=report_hours)
                json_report = report_gen.generate_json_report(hours=report_hours)
                csv_files = report_gen.generate_csv_export(hours=report_hours)
                
                st.success(f"✅ Reports generated! Check `./reports/` folder")
                st.text(f"Files created: summary.txt, report.json, {len(csv_files)} CSV files")
    
    # List existing reports
    reports_dir = Path("./reports")
    if reports_dir.exists():
        reports = list(reports_dir.glob("*"))
        if reports:
            st.subheader("📁 Recent Reports")
            
            report_files = sorted(reports, key=lambda x: x.stat().st_mtime, reverse=True)[:10]
            
            for report_file in report_files:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.text(report_file.name)
                with col2:
                    size = report_file.stat().st_size
                    if size < 1024:
                        st.text(f"{size} B")
                    elif size < 1024*1024:
                        st.text(f"{size/1024:.1f} KB")
                    else:
                        st.text(f"{size/1024/1024:.1f} MB")
                with col3:
                    mtime = datetime.fromtimestamp(report_file.stat().st_mtime)
                    st.text(mtime.strftime("%H:%M"))

def render_ai_insights():
    st.subheader("🤖 AI Insights")
    
    insights_gen = get_insights_generator()
    
    if not insights_gen.llm.is_available():
        st.warning("⚠️ AI features disabled. Groq API key not configured.")
        return
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        hours = st.selectbox("Time Period:", [1, 6, 12, 24], index=1, key="ai_hours")
        if st.button("🔄 Regenerate", use_container_width=True):
            st.cache_resource.clear()
    
    with col1:
        with st.spinner("🤖 AI analyzing..."):
            summary = insights_gen.generate_system_summary(hours=hours)
            st.info(summary)
    
    anomalies_df = query_anomalies(hours=hours)
    if not anomalies_df.empty:
        st.warning(f"⚠️ {len(anomalies_df)} Anomalies Detected")
        for _, row in anomalies_df.head(3).iterrows():
            severity_icons = {'critical': '🔴', 'high': '🟠', 'warning': '🟡', 'medium': '🟢'}
            icon = severity_icons.get(row['severity'], '⚪')
            st.text(f"{icon} {row['description']}")

def render_network_tab():
    st.subheader("🌐 Network Monitoring")
    hours = st.slider("Hours:", 1, 24, 6, key="network_hours")
    
    df_io = query_network_io(hours=hours)
    
    if df_io.empty:
        st.info("No network data yet. Run continuous mode to collect data.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        for interface in df_io['interface'].unique()[:5]:
            iface_data = df_io[df_io['interface'] == interface]
            fig.add_trace(go.Scatter(
                x=iface_data['timestamp'],
                y=iface_data['bytes_sent'] / 1024 / 1024,
                name=f"{interface}",
                mode='lines'
            ))
        
        fig.update_layout(
            title="Network Traffic (Sent)",
            yaxis_title="MB",
            height=350,
            template='plotly_dark'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure()
        for interface in df_io['interface'].unique()[:5]:
            iface_data = df_io[df_io['interface'] == interface]
            fig.add_trace(go.Scatter(
                x=iface_data['timestamp'],
                y=iface_data['bytes_recv'] / 1024 / 1024,
                name=f"{interface}",
                mode='lines'
            ))
        
        fig.update_layout(
            title="Network Traffic (Received)",
            yaxis_title="MB",
            height=350,
            template='plotly_dark'
        )
        st.plotly_chart(fig, use_container_width=True)

def render_battery_tab():
    st.subheader("🔋 Battery Monitoring")
    hours = st.slider("Hours:", 1, 48, 24, key="battery_hours")
    
    df = query_battery(hours=hours)
    
    if df.empty:
        st.info("No battery data available (or desktop system).")
        return
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['percent'],
        fill='tozeroy',
        line=dict(color='#00D9FF', width=3),
        name='Battery %'
    ))
    
    charging_periods = df[df['power_plugged'] == 1]
    if not charging_periods.empty:
        fig.add_trace(go.Scatter(
            x=charging_periods['timestamp'],
            y=charging_periods['percent'],
            mode='markers',
            marker=dict(color='#FFD700', size=10, symbol='star'),
            name='Charging'
        ))
    
    fig.update_layout(
        title="Battery Level Over Time",
        yaxis_title="Percent (%)",
        yaxis_range=[0, 100],
        height=400,
        template='plotly_dark'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        avg_percent = df['percent'].mean()
        st.metric("Average Level", f"{avg_percent:.1f}%")
    with col2:
        charging_time = (df['power_plugged'] == 1).sum() / len(df) * 100
        st.metric("Charging Time", f"{charging_time:.1f}%")
    with col3:
        latest = df.iloc[-1]
        if latest['time_left_minutes'] and latest['time_left_minutes'] > 0:
            st.metric("Time Remaining", f"{latest['time_left_minutes']:.0f} min")
        else:
            st.metric("Status", str(latest['status']).title())

def render_disk_io_tab():
    st.subheader("💿 Disk I/O Monitoring")
    hours = st.slider("Hours:", 1, 24, 6, key="disk_hours")
    
    df = query_disk_io(hours=hours)
    
    if df.empty:
        st.info("No disk I/O data yet. Run continuous mode to collect data.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        for disk in df['disk_name'].unique():
            disk_data = df[df['disk_name'] == disk]
            fig.add_trace(go.Scatter(
                x=disk_data['timestamp'],
                y=disk_data['read_bytes'] / 1024 / 1024,
                name=f"{disk}",
                mode='lines'
            ))
        
        fig.update_layout(
            title="Disk Read (MB)",
            yaxis_title="MB",
            height=350,
            template='plotly_dark'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure()
        for disk in df['disk_name'].unique():
            disk_data = df[df['disk_name'] == disk]
            fig.add_trace(go.Scatter(
                x=disk_data['timestamp'],
                y=disk_data['write_bytes'] / 1024 / 1024,
                name=f"{disk}",
                mode='lines'
            ))
        
        fig.update_layout(
            title="Disk Write (MB)",
            yaxis_title="MB",
            height=350,
            template='plotly_dark'
        )
        st.plotly_chart(fig, use_container_width=True)

def render_metrics_chart():
    st.subheader("📊 System Metrics Timeline")
    hours = st.slider("Hours:", 1, 24, 6, key="metrics_hours")
    df = query_system_metrics(hours=hours)
    
    if df.empty:
        st.info("No data yet.")
        return
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['timestamp'], y=df['cpu_percent'], name='CPU %', line=dict(color='#FF6B6B')))
    fig.add_trace(go.Scatter(x=df['timestamp'], y=df['memory_percent'], name='Memory %', yaxis='y2', line=dict(color='#4ECDC4')))
    fig.update_layout(
        title="CPU & Memory Over Time",
        yaxis=dict(title="CPU %", side='left'),
        yaxis2=dict(title="Memory %", overlaying='y', side='right'),
        hovermode='x unified',
        height=400,
        template='plotly_dark',
    )
    st.plotly_chart(fig, use_container_width=True)

def render_processes():
    st.subheader("🔍 Top Processes")
    df = query_process_data(hours=1)
    if df.empty:
        st.info("No process data yet.")
        return
    
    top_by_type = df.groupby('process_type')[['cpu_percent', 'memory_mb']].agg({'cpu_percent': 'mean', 'memory_mb': 'max'}).round(2).sort_values('cpu_percent', ascending=False)
    
    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure(data=[go.Bar(x=top_by_type.index, y=top_by_type['cpu_percent'], marker_color='#FF6B6B')])
        fig.update_layout(title="CPU by Process Type", height=300, template='plotly_dark')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure(data=[go.Bar(x=top_by_type.index, y=top_by_type['memory_mb'], marker_color='#4ECDC4')])
        fig.update_layout(title="Memory by Process Type", height=300, template='plotly_dark')
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Recent Top Processes")
    top_procs = df.nlargest(10, 'cpu_percent')[['process_name', 'cpu_percent', 'memory_mb', 'status']]
    st.dataframe(top_procs, use_container_width=True)

def render_cost():
    st.subheader("💰 Cost Analysis")
    hours = st.slider("Hours:", 1, 24, 6, key="cost_hours")
    df = query_cost_data(hours=hours)
    
    if df.empty:
        st.info("No cost data yet.")
        return
    
    latest_cost = df.iloc[-1]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Hourly Cost", f"${latest_cost['estimated_hourly_usd']:.4f}")
    with col2:
        st.metric("Daily Cost", f"${latest_cost['estimated_daily_usd']:.2f}")
    with col3:
        st.metric("Main Consumer", latest_cost['main_consumer_process'])
    
    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure(data=[go.Scatter(x=df['timestamp'], y=df['estimated_hourly_usd'], fill='tozeroy', line=dict(color='#FFA500'))])
        fig.update_layout(title="Cost Trend", yaxis_title="USD/Hour", height=300, template='plotly_dark')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if latest_cost['breakdown']:
            breakdown = latest_cost['breakdown']
            fig = go.Figure(data=[go.Pie(labels=list(breakdown.keys()), values=list(breakdown.values()), hole=0.3)])
            fig.update_layout(title="Cost Breakdown", height=300, template='plotly_dark')
            st.plotly_chart(fig, use_container_width=True)

def render_anomalies():
    st.subheader("⚠️ Anomaly Detection")
    hours = st.slider("Hours:", 1, 48, 24, key="anomaly_hours")
    df = query_anomalies(hours=hours)
    
    if df.empty:
        st.success("✅ No anomalies detected!")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    severity_counts = df['severity'].value_counts()
    
    with col1:
        st.metric("🔴 Critical", severity_counts.get('critical', 0))
    with col2:
        st.metric("🟠 High", severity_counts.get('high', 0))
    with col3:
        st.metric("🟡 Warning", severity_counts.get('warning', 0))
    with col4:
        st.metric("🟢 Medium", severity_counts.get('medium', 0))
    
    fig = go.Figure()
    for severity in df['severity'].unique():
        severity_df = df[df['severity'] == severity]
        fig.add_trace(go.Scatter(
            x=severity_df['timestamp'],
            y=severity_df['value'],
            mode='markers',
            name=severity,
            marker=dict(size=10),
        ))
    
    fig.update_layout(title="Anomalies Timeline", yaxis_title="Value", height=400, template='plotly_dark')
    st.plotly_chart(fig, use_container_width=True)
    
    st.dataframe(df[['timestamp', 'anomaly_type', 'severity', 'description']].head(20), use_container_width=True)

def render_ai_chat():
    st.subheader("💬 Ask AI About Your System")
    
    insights_gen = get_insights_generator()
    
    if not insights_gen.llm.is_available():
        st.warning("⚠️ AI chat disabled. Set GROQ_API_KEY.")
        return
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    
    if question := st.chat_input("Ask about your system..."):
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        
        with st.chat_message("assistant"):
            with st.spinner("🤖 Thinking..."):
                answer = insights_gen.answer_question(question)
                st.write(answer)
        
        st.session_state.chat_history.append({"role": "assistant", "content": answer})

def render_debug():
    st.subheader("🔧 Debug & Stats")
    with st.expander("Latest Metrics"):
        latest = get_latest_metrics()
        if latest is not None:
            st.json(latest.to_dict())
    
    with st.expander("Database Stats"):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        tables = [
            ('system_metrics', 'System Metrics'),
            ('process_data', 'Process Data'),
            ('cost_analysis', 'Cost Analysis'),
            ('anomalies', 'Anomalies'),
            ('performance_scores', 'Performance Scores'),
            ('predictions', 'Predictions'),
            ('network_io', 'Network I/O'),
            ('battery_status', 'Battery Status'),
            ('disk_io', 'Disk I/O'),
        ]
        
        for table, label in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                st.write(f"**{label}:** {count:,} records")
            except:
                st.write(f"**{label}:** Table not found")

def main():
    render_header()
    st.divider()
    render_metrics_cards()
    st.divider()
    
    # NEW SECTIONS
    col1, col2 = st.columns(2)
    with col1:
        render_performance_score_section()
    with col2:
        render_predictions_section()
    
    st.divider()
    render_reports_section()
    st.divider()
    
    render_ai_insights()
    st.divider()
    
    tabs = st.tabs([
        "📊 Metrics",
        "🔍 Processes",
        "💰 Cost",
        "⚠️ Anomalies",
        "🌐 Network",
        "🔋 Battery",
        "💿 Disk I/O",
        "💬 AI Chat",
        "🔧 Debug"
    ])
    
    with tabs[0]:
        render_metrics_chart()
    with tabs[1]:
        render_processes()
    with tabs[2]:
        render_cost()
    with tabs[3]:
        render_anomalies()
    with tabs[4]:
        render_network_tab()
    with tabs[5]:
        render_battery_tab()
    with tabs[6]:
        render_disk_io_tab()
    with tabs[7]:
        render_ai_chat()
    with tabs[8]:
        render_debug()
    
    st.divider()
    st.markdown("""
    **DevOps AI Coach v4.0** - Complete Edition
    - ✅ System monitoring | ✅ AI insights | ✅ Anomaly detection
    - ✅ **Performance scoring** | ✅ **Predictions** | ✅ **Report generation**
    - ✅ Network, Battery, Disk I/O | ✅ Interactive chat
    """)

if __name__ == "__main__":
    main()
