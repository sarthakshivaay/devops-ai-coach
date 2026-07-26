#!/usr/bin/env python3
"""
DevOps AI Coach - Main Agent (PostgreSQL-Integrated)
Continuous monitoring with real-time PostgreSQL storage
"""

import time
import logging
import signal
import sys
from pathlib import Path
from datetime import datetime
import os

# Project root setup
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Import existing modules
from agent.metrics_collector import MetricsCollector
from agent.alert_manager_postgres import AlertManagerPostgres

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/logs/agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global flag for graceful shutdown
running = True

def signal_handler(sig, frame):
    """Handle shutdown signals"""
    global running
    logger.info("🛑 Shutdown signal received. Stopping gracefully...")
    running = False

# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

class DevOpsAgent:
    """Main DevOps AI Coach Agent"""
    
    def __init__(self, interval=30):
        self.interval = interval
        self.device_name = os.getenv('DEVICE_NAME', "Sarthak's MacBook Air")

        logger.info("=" * 70)
        logger.info("🤖 DevOps AI Coach - PostgreSQL Agent Starting")
        logger.info("=" * 70)

        # Initialize collectors (MetricsCollector will register the device)
        logger.info("Initializing components...")
        self.metrics_collector = MetricsCollector(config={
            "device_name": self.device_name,
            "db_path": "./data/metrics_mac.db",
        })

        if not self.metrics_collector.device_id:
            logger.error("❌ Failed to register device in PostgreSQL. Cannot continue.")
            sys.exit(1)

        # Alert manager uses the registered device_id
        self.alert_manager = AlertManagerPostgres(
            device_id=self.metrics_collector.device_id
        )

        logger.info(f"✅ Device: {self.device_name} (ID: {self.metrics_collector.device_id})")
        logger.info(f"✅ Monitoring interval: {self.interval} seconds")
        logger.info(f"✅ Alert rules loaded: {len(self.alert_manager.alert_rules)}")
        logger.info("=" * 70)
    
    def monitoring_cycle(self):
        """Single monitoring cycle"""
        try:
            # Collect metrics
            metrics = self.metrics_collector.collect_metrics()
            
            if metrics:
                # Store in databases
                stored = self.metrics_collector.store_metrics(metrics)
                
                if stored:
                    # Check for alert conditions
                    alerts = self.alert_manager.check_thresholds(metrics)
                    
                    if alerts:
                        logger.info(f"🚨 Alerts generated: {len(alerts)}")
                else:
                    logger.warning("⚠️ Metrics collected but storage failed")
            else:
                logger.error("❌ Failed to collect metrics")
                
        except Exception as e:
            logger.error(f"❌ Monitoring cycle error: {e}", exc_info=True)
    
    def run_continuous(self):
        """Run continuous monitoring"""
        global running
        cycle_count = 0
        
        logger.info("🚀 Starting continuous monitoring...")
        logger.info("Press Ctrl+C to stop")
        logger.info("")
        
        while running:
            cycle_count += 1
            logger.info(f"[Cycle {cycle_count}] {datetime.now().strftime('%H:%M:%S')}")
            
            self.monitoring_cycle()
            
            if running:
                logger.info(f"⏳ Next cycle in {self.interval} seconds...")
                logger.info("")
                time.sleep(self.interval)
        
        logger.info("✅ Agent stopped gracefully")
        logger.info(f"Total cycles completed: {cycle_count}")

def main():
    """Main entry point"""
    # Get interval from environment or default to 30 seconds
    interval = int(os.getenv('MONITORING_INTERVAL', '30'))
    
    # Create and run agent
    agent = DevOpsAgent(interval=interval)
    agent.run_continuous()

if __name__ == "__main__":
    main()
