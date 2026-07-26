"""Windows Agent Starter - Connection test"""
import os
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_requirements():
    try:
        import psutil
        logger.info(f"✅ psutil installed: {psutil.__version__}")
    except ImportError:
        logger.error("❌ psutil not found. Install with: pip install psutil")
        return False
    return True

def check_postgres_connection(host, port, user, password, database):
    try:
        import psycopg2
        conn = psycopg2.connect(host=host, port=port, user=user, password=password, database=database, connect_timeout=5)
        logger.info(f"✅ Connected to PostgreSQL at {host}:{port}")
        conn.close()
        return True
    except Exception as e:
        logger.error(f"❌ PostgreSQL connection failed: {e}")
        return False

def main():
    logger.info("="*60)
    logger.info("🖥️  WINDOWS AGENT INITIALIZATION")
    logger.info("="*60)
    
    if not check_requirements():
        sys.exit(1)
    
    postgres_host = os.getenv('POSTGRES_HOST', 'your-mac-ip-or-hostname')
    postgres_port = int(os.getenv('POSTGRES_PORT', '5432'))
    postgres_user = os.getenv('POSTGRES_USER', 'devops_user')
    postgres_password = os.getenv('POSTGRES_PASSWORD', 'devops_password')
    postgres_db = os.getenv('POSTGRES_DB', 'devops_ai_coach')
    
    logger.info(f"PostgreSQL Host: {postgres_host}")
    logger.info(f"PostgreSQL Port: {postgres_port}")
    
    if not check_postgres_connection(postgres_host, postgres_port, postgres_user, postgres_password, postgres_db):
        logger.error("❌ Cannot connect to PostgreSQL!")
        logger.error("Get Mac IP: ifconfig | grep 'inet ' | grep -v 127.0.0.1")
        logger.error("Set: set POSTGRES_HOST=<mac-ip>")
        sys.exit(1)
    
    logger.info("✅ All checks passed!")

if __name__ == "__main__":
    main()
