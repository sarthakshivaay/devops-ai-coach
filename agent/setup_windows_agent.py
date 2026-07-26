"""Automated Windows Agent Setup"""
import os
import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def setup_windows_agent():
    logger.info("="*60)
    logger.info("🖥️  SETTING UP WINDOWS AGENT")
    logger.info("="*60)
    
    logger.info("\n[1/5] Checking environment...")
    try:
        import psutil
        logger.info("✅ psutil available")
    except ImportError:
        logger.error("❌ Run: pip install psutil")
        return False
    
    try:
        import psycopg2
        logger.info("✅ psycopg2 available")
    except ImportError:
        logger.error("❌ Run: pip install psycopg2-binary")
        return False
    
    logger.info("\n[2/5] Creating directory structure...")
    for d in ['agent', 'utils', 'data/logs', 'config']:
        Path(d).mkdir(parents=True, exist_ok=True)
        logger.info(f"  ✅ {d}/")
    
    logger.info("\n[3/5] Creating __init__ files...")
    for module in ['agent', 'utils']:
        (Path(module) / '__init__.py').touch()
        logger.info(f"  ✅ {module}/__init__.py")
    
    logger.info("\n✅ SETUP COMPLETE!")
    logger.info("\nNEXT STEPS:")
    logger.info("1. pip install psutil psycopg2-binary")
    logger.info("2. Copy utils/db_postgres.py from Mac")
    logger.info("3. Copy agent/metrics_collector.py from Mac")
    logger.info("4. Copy agent/alert_manager_postgres.py from Mac")
    logger.info("5. Get Mac IP: ifconfig | grep 'inet ' | grep -v 127.0.0.1")
    logger.info("6. Set: set POSTGRES_HOST=<mac-ip>")
    logger.info("7. Run: python agent/agent_windows.py")
    
    return True

if __name__ == "__main__":
    setup_windows_agent()
