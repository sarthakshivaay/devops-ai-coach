"""
Standard metrics queries used across all dashboard pages
Ensures consistency in data fetching across all 5 core metrics
"""

# === STANDARD COLUMNS ===
# Always fetch these 5 core metrics + metadata
STANDARD_METRICS_COLUMNS = """
    m.metric_id,
    m.timestamp,
    m.device_id,
    d.device_name,
    m.cpu_percent,
    m.memory_percent,
    m.disk_percent,
    m.network_sent_mb,
    m.network_recv_mb
"""

# === STANDARD QUERIES ===

def get_recent_metrics_query(hours=24, limit=2000):
    """Get recent metrics with time filter"""
    return f"""
        SELECT {STANDARD_METRICS_COLUMNS}
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        WHERE m.timestamp >= NOW() - INTERVAL '{hours} hours'
        ORDER BY m.timestamp DESC
        LIMIT {limit}
    """

def get_metrics_by_device_query(device_id, hours=24):
    """Get metrics for specific device"""
    return f"""
        SELECT {STANDARD_METRICS_COLUMNS}
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        WHERE m.device_id = {device_id}
          AND m.timestamp >= NOW() - INTERVAL '{hours} hours'
        ORDER BY m.timestamp ASC
    """

def get_all_metrics_query(limit=2000):
    """Get all metrics without time filter"""
    return f"""
        SELECT {STANDARD_METRICS_COLUMNS}
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        ORDER BY m.timestamp DESC
        LIMIT {limit}
    """

def get_metrics_with_interval_query(interval='1 hour'):
    """Get metrics with custom interval"""
    return f"""
        SELECT {STANDARD_METRICS_COLUMNS}
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        WHERE m.timestamp >= NOW() - INTERVAL '{interval}'
        ORDER BY m.timestamp ASC
    """

def get_latest_metric_per_device_query():
    """Get latest metric for each device"""
    return f"""
        SELECT DISTINCT ON (d.device_id)
            {STANDARD_METRICS_COLUMNS}
        FROM metrics m
        JOIN devices d ON m.device_id = d.device_id
        ORDER BY d.device_id, m.timestamp DESC
    """

# === METRIC DEFINITIONS ===
METRIC_COLUMNS = [
    'cpu_percent',
    'memory_percent', 
    'disk_percent',
    'network_sent_mb',
    'network_recv_mb'
]

METRIC_DISPLAY_NAMES = {
    'cpu_percent': 'CPU %',
    'memory_percent': 'Memory %',
    'disk_percent': 'Disk %',
    'network_sent_mb': 'Network Sent (MB)',
    'network_recv_mb': 'Network Received (MB)'
}

METRIC_COLORS = {
    'cpu_percent': '#3b82f6',      # Blue
    'memory_percent': '#10b981',   # Green
    'disk_percent': '#f59e0b',     # Orange
    'network_sent_mb': '#ef4444',  # Red
    'network_recv_mb': '#8b5cf6'   # Purple
}

METRIC_ICONS = {
    'cpu_percent': '💻',
    'memory_percent': '💾',
    'disk_percent': '💿',
    'network_sent_mb': '📤',
    'network_recv_mb': '📥'
}

def convert_metrics_to_float(df):
    """Convert all metric columns to float for calculations"""
    for col in METRIC_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype(float)
    return df
