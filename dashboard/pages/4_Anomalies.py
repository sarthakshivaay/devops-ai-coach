"""
Anomaly Detection Dashboard - Full Multi-Metric Analysis
Detects anomalies in: CPU, Memory, Disk, Network Sent, Network Received
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Anomalies", page_icon="🔍", layout="wide")

from utils.session_handler import require_login
from utils.db_postgres import db

require_login()

st.title("🔍 Multi-Metric Anomaly Detection")
st.write("Statistical analysis across CPU, Memory, Disk, and Network metrics")
st.write("---")

# === DETECTION PARAMETERS ===
SIGMA_THRESHOLD = 2.0  # Standard deviations

try:
    # === FETCH ALL METRICS ===
    metrics_query = """
        SELECT 
            m.metric_id,
            m.timestamp,
            d.device_name,
            m.cpu_percent,
            m.memory_percent,
            m.disk_percent,
            m.network_sent_mb,
            m.network_recv_mb
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        ORDER BY m.timestamp DESC
        LIMIT 2000
    """
    
    metrics_data = db.execute_query(metrics_query)
    
    if metrics_data and len(metrics_data) > 10:
        df = pd.DataFrame(metrics_data)
        
        # Convert to float
        numeric_cols = ['cpu_percent', 'memory_percent', 'disk_percent', 'network_sent_mb', 'network_recv_mb']
        for col in numeric_cols:
            df[col] = df[col].astype(float)
        
        # === CALCULATE STATISTICS FOR ALL METRICS ===
        stats = {}
        thresholds = {}
        
        for metric in numeric_cols:
            mean = df[metric].mean()
            std = df[metric].std()
            threshold = mean + (SIGMA_THRESHOLD * std)
            
            stats[metric] = {'mean': mean, 'std': std}
            thresholds[metric] = threshold
            
            # Detect anomalies
            df[f'{metric}_anomaly'] = df[metric] > threshold
            df[f'{metric}_deviation'] = (df[metric] - mean) / std
        
        # Overall anomaly flag (any metric anomalous)
        df['is_anomaly'] = (
            df['cpu_percent_anomaly'] | 
            df['memory_percent_anomaly'] | 
            df['disk_percent_anomaly'] |
            df['network_sent_mb_anomaly'] |
            df['network_recv_mb_anomaly']
        )
        
        anomalies_df = df[df['is_anomaly']].copy()
        
        # Time-based counts
        now = datetime.now()
        last_hour = len(anomalies_df[anomalies_df['timestamp'] >= now - timedelta(hours=1)])
        last_24h = len(anomalies_df[anomalies_df['timestamp'] >= now - timedelta(hours=24)])
        total = len(anomalies_df)
        
        # === METRICS ROW ===
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Total Anomalies", total)
        with col2:
            st.metric("Last Hour", last_hour, delta=None, delta_color="inverse")
        with col3:
            st.metric("Last 24h", last_24h)
        with col4:
            st.metric("CPU Spikes", int(df['cpu_percent_anomaly'].sum()))
        with col5:
            st.metric("Memory Spikes", int(df['memory_percent_anomaly'].sum()))
        
        st.write("---")
        
        # === TABS ===
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📋 Anomaly List", "📈 All Metrics", "⚙️ Statistics"])
        
        # ============================================================================
        # TAB 1: OVERVIEW
        # ============================================================================
        with tab1:
            st.subheader("📊 Anomaly Detection Overview")
            
            # Detection parameters
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Detection Settings:**")
                st.write(f"• Threshold: {SIGMA_THRESHOLD}σ (standard deviations)")
                st.write(f"• Total samples analyzed: {len(df)}")
                st.write(f"• Anomaly rate: {(total/len(df)*100):.1f}%")
                st.write(f"• Time range: Last {(df['timestamp'].max() - df['timestamp'].min()).days} days")
            
            with col2:
                st.write("**Baselines (Mean ± Std):**")
                st.write(f"• CPU: {stats['cpu_percent']['mean']:.1f}% ± {stats['cpu_percent']['std']:.1f}%")
                st.write(f"• Memory: {stats['memory_percent']['mean']:.1f}% ± {stats['memory_percent']['std']:.1f}%")
                st.write(f"• Disk: {stats['disk_percent']['mean']:.2f}% ± {stats['disk_percent']['std']:.2f}%")
                st.write(f"• Net Sent: {stats['network_sent_mb']['mean']:.1f} ± {stats['network_sent_mb']['std']:.1f} MB")
                st.write(f"• Net Recv: {stats['network_recv_mb']['mean']:.1f} ± {stats['network_recv_mb']['std']:.1f} MB")
            
            st.write("---")
            
            # === COMBINED ANOMALY VIEW ===
            st.subheader("🔍 Anomaly Timeline - All Metrics")
            
            fig = make_subplots(
                rows=3, cols=1,
                subplot_titles=('CPU & Memory', 'Disk', 'Network'),
                shared_xaxes=True,
                vertical_spacing=0.1
            )
            
            # Row 1: CPU & Memory
            fig.add_trace(go.Scatter(x=df['timestamp'], y=df['cpu_percent'], 
                                     name='CPU %', line=dict(color='#3b82f6')), row=1, col=1)
            fig.add_trace(go.Scatter(x=df['timestamp'], y=df['memory_percent'], 
                                     name='Memory %', line=dict(color='#10b981')), row=1, col=1)
            
            # Mark CPU anomalies
            cpu_anom = df[df['cpu_percent_anomaly']]
            if not cpu_anom.empty:
                fig.add_trace(go.Scatter(x=cpu_anom['timestamp'], y=cpu_anom['cpu_percent'],
                                         mode='markers', name='CPU Anomaly', 
                                         marker=dict(color='red', size=8, symbol='x')), row=1, col=1)
            
            # Row 2: Disk
            fig.add_trace(go.Scatter(x=df['timestamp'], y=df['disk_percent'], 
                                     name='Disk %', line=dict(color='#f59e0b')), row=2, col=1)
            
            # Row 3: Network
            fig.add_trace(go.Scatter(x=df['timestamp'], y=df['network_sent_mb'], 
                                     name='Net Sent MB', line=dict(color='#ef4444')), row=3, col=1)
            fig.add_trace(go.Scatter(x=df['timestamp'], y=df['network_recv_mb'], 
                                     name='Net Recv MB', line=dict(color='#8b5cf6')), row=3, col=1)
            
            fig.update_layout(height=800, showlegend=True, hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True)
        
        # ============================================================================
        # TAB 2: ANOMALY LIST
        # ============================================================================
        with tab2:
            st.subheader("📋 Detected Anomalies")
            
            if not anomalies_df.empty:
                st.write(f"**{len(anomalies_df)} anomalies detected**")
                
                # Determine anomaly type
                def get_anomaly_type(row):
                    types = []
                    if row['cpu_percent_anomaly']: types.append('CPU')
                    if row['memory_percent_anomaly']: types.append('Memory')
                    if row['disk_percent_anomaly']: types.append('Disk')
                    if row['network_sent_mb_anomaly']: types.append('Net-Sent')
                    if row['network_recv_mb_anomaly']: types.append('Net-Recv')
                    return ', '.join(types)
                
                anomalies_df['type'] = anomalies_df.apply(get_anomaly_type, axis=1)
                
                # Calculate max deviation for severity
                def get_severity(row):
                    max_dev = max(
                        row['cpu_percent_deviation'],
                        row['memory_percent_deviation'],
                        row['disk_percent_deviation'],
                        row['network_sent_mb_deviation'],
                        row['network_recv_mb_deviation']
                    )
                    if max_dev > 3: return '🔴 Critical'
                    elif max_dev > 2.5: return '🟠 High'
                    else: return '🟡 Medium'
                
                anomalies_df['severity'] = anomalies_df.apply(get_severity, axis=1)
                
                # Display table
                display_cols = ['timestamp', 'device_name', 'type', 'severity',
                               'cpu_percent', 'memory_percent', 'disk_percent',
                               'network_sent_mb', 'network_recv_mb']
                
                st.dataframe(
                    anomalies_df[display_cols].rename(columns={
                        'timestamp': 'Time',
                        'device_name': 'Device',
                        'type': 'Anomaly Type',
                        'severity': 'Severity',
                        'cpu_percent': 'CPU %',
                        'memory_percent': 'Mem %',
                        'disk_percent': 'Disk %',
                        'network_sent_mb': 'Net Sent (MB)',
                        'network_recv_mb': 'Net Recv (MB)'
                    }),
                    use_container_width=True,
                    height=500
                )
                
                # Export
                csv = anomalies_df.to_csv(index=False)
                st.download_button(
                    "📥 Download Anomalies CSV",
                    csv,
                    f"anomalies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    "text/csv"
                )
            else:
                st.success("✅ No anomalies detected!")
                st.info("All metrics within normal bounds (±2σ)")
        
        # ============================================================================
        # TAB 3: ALL METRICS DETAIL
        # ============================================================================
        with tab3:
            st.subheader("📈 Individual Metric Analysis")
            
            metric_choice = st.selectbox(
                "Select Metric",
                ['CPU %', 'Memory %', 'Disk %', 'Network Sent (MB)', 'Network Received (MB)']
            )
            
            metric_map = {
                'CPU %': 'cpu_percent',
                'Memory %': 'memory_percent',
                'Disk %': 'disk_percent',
                'Network Sent (MB)': 'network_sent_mb',
                'Network Received (MB)': 'network_recv_mb'
            }
            
            selected_metric = metric_map[metric_choice]
            
            # Plot selected metric
            fig = go.Figure()
            
            # Normal values
            normal = df[~df[f'{selected_metric}_anomaly']]
            fig.add_trace(go.Scatter(
                x=normal['timestamp'],
                y=normal[selected_metric],
                mode='lines',
                name='Normal',
                line=dict(color='blue', width=1.5)
            ))
            
            # Anomalies
            anom = df[df[f'{selected_metric}_anomaly']]
            if not anom.empty:
                fig.add_trace(go.Scatter(
                    x=anom['timestamp'],
                    y=anom[selected_metric],
                    mode='markers',
                    name='Anomaly',
                    marker=dict(color='red', size=10, symbol='x', line=dict(width=2))
                ))
            
            # Threshold & mean lines
            threshold = thresholds[selected_metric]
            mean = stats[selected_metric]['mean']
            
            fig.add_hline(y=threshold, line_dash="dash", line_color="orange",
                         annotation_text=f"Threshold ({threshold:.2f})")
            fig.add_hline(y=mean, line_dash="dot", line_color="green",
                         annotation_text=f"Mean ({mean:.2f})")
            
            fig.update_layout(
                title=f'{metric_choice} with Anomaly Detection',
                xaxis_title='Time',
                yaxis_title=metric_choice,
                hovermode='x unified',
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Stats
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Mean", f"{mean:.2f}")
            with col2:
                st.metric("Std Dev", f"{stats[selected_metric]['std']:.2f}")
            with col3:
                st.metric("Threshold", f"{threshold:.2f}")
        
        # ============================================================================
        # TAB 4: STATISTICS
        # ============================================================================
        with tab4:
            st.subheader("📊 Statistical Analysis")
            
            # Anomaly distribution by type
            col1, col2 = st.columns(2)
            
            with col1:
                type_counts = {
                    'CPU': int(df['cpu_percent_anomaly'].sum()),
                    'Memory': int(df['memory_percent_anomaly'].sum()),
                    'Disk': int(df['disk_percent_anomaly'].sum()),
                    'Net Sent': int(df['network_sent_mb_anomaly'].sum()),
                    'Net Recv': int(df['network_recv_mb_anomaly'].sum())
                }
                
                fig = px.bar(x=list(type_counts.keys()), y=list(type_counts.values()),
                            title='Anomaly Count by Metric Type',
                            labels={'x': 'Metric', 'y': 'Count'},
                            color=list(type_counts.values()),
                            color_continuous_scale='Reds')
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Anomaly rate pie chart
                normal_count = len(df) - total
                pie_data = pd.DataFrame({
                    'Status': ['Normal', 'Anomalous'],
                    'Count': [normal_count, total]
                })
                
                fig = px.pie(pie_data, values='Count', names='Status',
                            title='Overall Data Quality',
                            color='Status',
                            color_discrete_map={'Normal': 'green', 'Anomalous': 'red'})
                st.plotly_chart(fig, use_container_width=True)
            
            # Distribution histograms
            st.subheader("📊 Metric Distributions")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                fig = go.Figure()
                fig.add_trace(go.Histogram(x=df['cpu_percent'], nbinsx=30, marker_color='#3b82f6'))
                fig.add_vline(x=thresholds['cpu_percent'], line_dash="dash", line_color="red")
                fig.update_layout(title='CPU Distribution', xaxis_title='CPU %', height=300)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = go.Figure()
                fig.add_trace(go.Histogram(x=df['memory_percent'], nbinsx=30, marker_color='#10b981'))
                fig.add_vline(x=thresholds['memory_percent'], line_dash="dash", line_color="red")
                fig.update_layout(title='Memory Distribution', xaxis_title='Memory %', height=300)
                st.plotly_chart(fig, use_container_width=True)
            
            with col3:
                fig = go.Figure()
                fig.add_trace(go.Histogram(x=df['disk_percent'], nbinsx=30, marker_color='#f59e0b'))
                fig.add_vline(x=thresholds['disk_percent'], line_dash="dash", line_color="red")
                fig.update_layout(title='Disk Distribution', xaxis_title='Disk %', height=300)
                st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.warning("⚠️ Not enough data for anomaly detection")
        st.info("💡 Need at least 10 samples. Keep collector running!")

except Exception as e:
    st.error(f"❌ Error: {e}")
    import traceback
    st.code(traceback.format_exc())

st.write("---")
st.caption("💡 Detecting anomalies across 5 metrics: CPU, Memory, Disk, Network Sent, Network Received")
