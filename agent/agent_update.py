"""
Add this to your agent.py after imports and before main loop
"""

# ADD THESE IMPORTS at the top
from metrics_collector import MetricsCollector
from alert_manager_postgres import AlertManagerPostgres

# REPLACE the metrics collection section in your continuous loop with:

# Initialize collectors (do this ONCE before loop)
metrics_collector = MetricsCollector(config={'device_name': DEVICE_NAME})
alert_manager = AlertManagerPostgres(device_id=metrics_collector.device_id)

# In your main monitoring loop, REPLACE metrics collection with:
def monitoring_cycle():
    """Single monitoring cycle with PostgreSQL"""
    # Collect and store metrics
    metrics = metrics_collector.collect_metrics()
    
    if metrics:
        # Store in databases
        metrics_collector.store_metrics(metrics)
        
        # Check for alert conditions
        alert_manager.check_thresholds(metrics)
        
        logger.info(f"✅ Cycle complete: Metrics stored, alerts checked")
    else:
        logger.warning("⚠️ Failed to collect metrics")

