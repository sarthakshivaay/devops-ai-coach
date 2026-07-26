"""
DevOps AI Coach - Metrics Collector with PostgreSQL Support
Collects system metrics and writes to both SQLite (backup) and PostgreSQL (primary)
"""

import psutil
import platform
import socket
import sqlite3
import logging
from datetime import datetime
import os
import sys
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.db_postgres import db as postgres_db

logger = logging.getLogger(__name__)

class MetricsCollector:
    """Collect and store system metrics"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.device_name = self.config.get('device_name') or self.get_device_name()
        self.device_id = None
        
        # SQLite backup
        self.db_path = self.config.get('db_path', './data/metrics_mac.db')
        
        # Register device in PostgreSQL
        self.register_device()
    
    def get_device_name(self):
        """Get device name from system"""
        try:
            return socket.gethostname()
        except Exception:
            return platform.node() or "Unknown Device"
    
    def register_device(self):
        """Register this device in PostgreSQL"""
        try:
            hostname = socket.gethostname()

            # Get IP address
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                ip_address = s.getsockname()[0]
                s.close()
            except Exception:
                ip_address = "127.0.0.1"

            device_type = "workstation"
            platform_name = platform.system()

            # 1) Try to find existing device by name
            select_sql = """
                SELECT device_id
                FROM devices
                WHERE device_name = %s
                ORDER BY device_id
                LIMIT 1;
            """
            rows = postgres_db.execute_query(select_sql, (self.device_name,))

            if rows and len(rows) > 0 and "device_id" in rows[0]:
                self.device_id = rows[0]["device_id"]
                logger.info(f"✅ Existing device found: {self.device_name} (ID: {self.device_id})")
                return

            # 2) If not found, insert new device
            insert_sql = """
                INSERT INTO devices (device_name, hostname, ip_address, device_type, platform, status, is_active)
                VALUES (%s, %s, %s, %s, %s, 'online', TRUE)
                RETURNING device_id;
            """
            rows = postgres_db.execute_query(insert_sql, (
                self.device_name,
                hostname,
                ip_address,
                device_type,
                platform_name,
            ))

            if rows and len(rows) > 0 and "device_id" in rows[0]:
                self.device_id = rows[0]["device_id"]
                logger.info(f"✅ Device registered: {self.device_name} (ID: {self.device_id})")
            else:
                logger.error(f"❌ Failed to register device: {self.device_name}")
                self.device_id = None

        except Exception as e:
            logger.error(f"Device registration error: {e}", exc_info=True)
            self.device_id = None
    
    def collect_metrics(self):
        """Collect current system metrics"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Disk
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # Network
            net_io = psutil.net_io_counters()
            network_sent_mb = round(net_io.bytes_sent / (1024 * 1024), 2)
            network_recv_mb = round(net_io.bytes_recv / (1024 * 1024), 2)
            
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'device_name': self.device_name,
                'cpu_percent': round(cpu_percent, 2),
                'memory_percent': round(memory_percent, 2),
                'disk_percent': round(disk_percent, 2),
                'network_sent_mb': network_sent_mb,
                'network_recv_mb': network_recv_mb,
            }
            
            logger.info(f"📊 Metrics: CPU={cpu_percent:.1f}% | Memory={memory_percent:.1f}% | Disk={disk_percent:.1f}%")
            
            return metrics
            
        except Exception as e:
            logger.error(f"Metrics collection error: {e}", exc_info=True)
            return None
    
    def store_metrics(self, metrics):
        """Store metrics in both PostgreSQL (primary) and SQLite (backup)"""
        if not metrics:
            return False
        
        success = False
        
        # 1. Store in PostgreSQL (PRIMARY)
        if self.device_id:
            try:
                sql = """
                    INSERT INTO metrics (device_id, cpu_percent, memory_percent, disk_percent,
                                         network_sent_mb, network_recv_mb)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING metric_id;
                """
                rows = postgres_db.execute_query(sql, (
                    self.device_id,
                    metrics['cpu_percent'],
                    metrics['memory_percent'],
                    metrics['disk_percent'],
                    metrics.get('network_sent_mb'),
                    metrics.get('network_recv_mb'),
                ))

                if rows and len(rows) > 0 and "metric_id" in rows[0]:
                    metric_id = rows[0]["metric_id"]
                    logger.debug(f"✅ PostgreSQL: Metric stored (ID: {metric_id})")
                    success = True

                    # Update heartbeat/status in devices table
                    hb_sql = """
                        UPDATE devices
                        SET last_heartbeat = NOW(),
                            status = 'online',
                            is_active = TRUE,
                            updated_at = NOW()
                        WHERE device_id = %s;
                    """
                    postgres_db.execute_query(hb_sql, (self.device_id,))
                else:
                    logger.warning("⚠️ PostgreSQL: Metric insert returned no metric_id")
            except Exception as e:
                logger.error(f"❌ PostgreSQL storage error: {e}", exc_info=True)
        
        # 2. Store in SQLite (BACKUP)
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO metrics (timestamp, device_name, cpu_percent, memory_percent, 
                                     disk_percent, network_sent_mb, network_recv_mb)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                metrics['timestamp'],
                metrics['device_name'],
                metrics['cpu_percent'],
                metrics['memory_percent'],
                metrics['disk_percent'],
                metrics.get('network_sent_mb'),
                metrics.get('network_recv_mb')
            ))
            
            conn.commit()
            conn.close()
            logger.debug("✅ SQLite: Backup stored")
            
        except Exception as e:
            logger.debug(f"SQLite backup error (non-critical): {e}")
        
        return success
    
    def collect_and_store(self):
        """Collect metrics and store in databases"""
        metrics = self.collect_metrics()
        if metrics:
            return self.store_metrics(metrics)
        return False
