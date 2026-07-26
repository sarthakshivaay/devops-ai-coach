"""
DevOps AI Coach - Network Monitoring
Detailed network metrics and connection tracking
"""
import psutil
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings

logger = logging.getLogger(__name__)

class NetworkMonitor:
    """Monitor network usage and connections"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self._create_tables()
    
    def _create_tables(self):
        """Create network-specific tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Network I/O table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS network_io (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    interface TEXT,
                    bytes_sent INTEGER,
                    bytes_recv INTEGER,
                    packets_sent INTEGER,
                    packets_recv INTEGER,
                    errin INTEGER,
                    errout INTEGER,
                    dropin INTEGER,
                    dropout INTEGER,
                    speed_mbps REAL
                )
            """)
            
            # Active connections table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS network_connections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    connection_type TEXT,
                    status TEXT,
                    local_address TEXT,
                    remote_address TEXT,
                    process_name TEXT,
                    process_id INTEGER
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_network_io_timestamp ON network_io(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_network_connections_timestamp ON network_connections(timestamp)")
            
            conn.commit()
            conn.close()
            logger.info("✓ Network monitoring tables created")
        except Exception as e:
            logger.error(f"Error creating network tables: {e}")
    
    def collect_network_io(self) -> List[Dict]:
        """Collect network I/O stats per interface"""
        try:
            net_io = psutil.net_io_counters(pernic=True)
            results = []
            
            for interface, stats in net_io.items():
                # Skip loopback
                if interface.startswith('lo'):
                    continue
                
                results.append({
                    'device_name': self.device_name,
                    'interface': interface,
                    'bytes_sent': stats.bytes_sent,
                    'bytes_recv': stats.bytes_recv,
                    'packets_sent': stats.packets_sent,
                    'packets_recv': stats.packets_recv,
                    'errin': stats.errin,
                    'errout': stats.errout,
                    'dropin': stats.dropin,
                    'dropout': stats.dropout,
                    'speed_mbps': round((stats.bytes_sent + stats.bytes_recv) / 1024 / 1024, 2),
                })
            
            return results
        except Exception as e:
            logger.error(f"Error collecting network I/O: {e}")
            return []
    
    def collect_connections(self) -> List[Dict]:
        """Collect active network connections"""
        try:
            # Try to get connections, catch permission errors gracefully
            try:
                connections = psutil.net_connections(kind='inet')
            except psutil.AccessDenied:
                logger.debug("Access denied for full connection list, using limited data")
                connections = []
            
            results = []
            
            for conn in connections[:50]:  # Limit to top 50
                try:
                    # Safely get process info
                    process_name = "Unknown"
                    if conn.pid:
                        try:
                            process = psutil.Process(conn.pid)
                            process_name = process.name()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    local_addr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A"
                    remote_addr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
                    
                    results.append({
                        'device_name': self.device_name,
                        'connection_type': str(conn.type),
                        'status': conn.status,
                        'local_address': local_addr,
                        'remote_address': remote_addr,
                        'process_name': process_name,
                        'process_id': conn.pid or 0,
                    })
                except Exception as e:
                    logger.debug(f"Skipping connection: {e}")
                    continue
            
            return results
        except Exception as e:
            logger.debug(f"Network connections unavailable: {e}")
            return []
    
    def store_network_io(self, data: List[Dict]) -> bool:
        """Store network I/O data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for item in data:
                cursor.execute("""
                    INSERT INTO network_io (
                        device_name, interface, bytes_sent, bytes_recv,
                        packets_sent, packets_recv, errin, errout,
                        dropin, dropout, speed_mbps
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item['device_name'], item['interface'],
                    item['bytes_sent'], item['bytes_recv'],
                    item['packets_sent'], item['packets_recv'],
                    item['errin'], item['errout'],
                    item['dropin'], item['dropout'],
                    item['speed_mbps'],
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing network I/O: {e}")
            return False
    
    def store_connections(self, data: List[Dict]) -> bool:
        """Store network connections"""
        if not data:
            return False
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for item in data:
                cursor.execute("""
                    INSERT INTO network_connections (
                        device_name, connection_type, status,
                        local_address, remote_address,
                        process_name, process_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    item['device_name'], item['connection_type'],
                    item['status'], item['local_address'],
                    item['remote_address'], item['process_name'],
                    item['process_id'],
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing connections: {e}")
            return False
