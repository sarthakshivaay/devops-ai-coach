"""
DevOps AI Coach - Hardware Monitoring
Temperature, battery, and disk I/O monitoring
"""
import psutil
import sqlite3
import sys
from pathlib import Path
from typing import Dict, Optional
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings

logger = logging.getLogger(__name__)

class HardwareMonitor:
    """Monitor hardware sensors and I/O"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self._create_tables()
    
    def _create_tables(self):
        """Create hardware monitoring tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Temperature sensors
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS temperature_sensors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    sensor_name TEXT,
                    temperature_celsius REAL,
                    high_threshold REAL,
                    critical_threshold REAL
                )
            """)
            
            # Battery status
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS battery_status (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    percent REAL,
                    power_plugged BOOLEAN,
                    time_left_minutes INTEGER,
                    status TEXT
                )
            """)
            
            # Disk I/O
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS disk_io (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    disk_name TEXT,
                    read_count INTEGER,
                    write_count INTEGER,
                    read_bytes INTEGER,
                    write_bytes INTEGER,
                    read_time_ms INTEGER,
                    write_time_ms INTEGER
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_temp_timestamp ON temperature_sensors(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_battery_timestamp ON battery_status(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_disk_io_timestamp ON disk_io(timestamp)")
            
            conn.commit()
            conn.close()
            logger.info("✓ Hardware monitoring tables created")
        except Exception as e:
            logger.error(f"Error creating hardware tables: {e}")
    
    def collect_temperatures(self) -> Dict:
        """Collect temperature sensor data"""
        try:
            if hasattr(psutil, "sensors_temperatures"):
                temps = psutil.sensors_temperatures()
                
                if temps:
                    results = []
                    for name, entries in temps.items():
                        for entry in entries:
                            results.append({
                                'device_name': self.device_name,
                                'sensor_name': f"{name}_{entry.label}" if entry.label else name,
                                'temperature_celsius': entry.current,
                                'high_threshold': entry.high if entry.high else None,
                                'critical_threshold': entry.critical if entry.critical else None,
                            })
                    return results
            
            return []
        except Exception as e:
            logger.debug(f"Temperature sensors not available: {e}")
            return []
    
    def collect_battery(self) -> Optional[Dict]:
        """Collect battery status"""
        try:
            if hasattr(psutil, "sensors_battery"):
                battery = psutil.sensors_battery()
                
                if battery:
                    return {
                        'device_name': self.device_name,
                        'percent': battery.percent,
                        'power_plugged': battery.power_plugged,
                        'time_left_minutes': battery.secsleft // 60 if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None,
                        'status': 'charging' if battery.power_plugged else 'discharging',
                    }
            
            return None
        except Exception as e:
            logger.debug(f"Battery info not available: {e}")
            return None
    
    def collect_disk_io(self) -> Dict:
        """Collect disk I/O statistics"""
        try:
            disk_io = psutil.disk_io_counters(perdisk=True)
            results = []
            
            for disk_name, stats in disk_io.items():
                results.append({
                    'device_name': self.device_name,
                    'disk_name': disk_name,
                    'read_count': stats.read_count,
                    'write_count': stats.write_count,
                    'read_bytes': stats.read_bytes,
                    'write_bytes': stats.write_bytes,
                    'read_time_ms': stats.read_time,
                    'write_time_ms': stats.write_time,
                })
            
            return results
        except Exception as e:
            logger.error(f"Error collecting disk I/O: {e}")
            return []
    
    def store_temperatures(self, data: list) -> bool:
        """Store temperature data"""
        if not data:
            return False
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for item in data:
                cursor.execute("""
                    INSERT INTO temperature_sensors (
                        device_name, sensor_name, temperature_celsius,
                        high_threshold, critical_threshold
                    ) VALUES (?, ?, ?, ?, ?)
                """, (
                    item['device_name'], item['sensor_name'],
                    item['temperature_celsius'], item['high_threshold'],
                    item['critical_threshold'],
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing temperatures: {e}")
            return False
    
    def store_battery(self, data: Dict) -> bool:
        """Store battery data"""
        if not data:
            return False
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO battery_status (
                    device_name, percent, power_plugged,
                    time_left_minutes, status
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                data['device_name'], data['percent'],
                data['power_plugged'], data['time_left_minutes'],
                data['status'],
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing battery: {e}")
            return False
    
    def store_disk_io(self, data: list) -> bool:
        """Store disk I/O data"""
        if not data:
            return False
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for item in data:
                cursor.execute("""
                    INSERT INTO disk_io (
                        device_name, disk_name, read_count, write_count,
                        read_bytes, write_bytes, read_time_ms, write_time_ms
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item['device_name'], item['disk_name'],
                    item['read_count'], item['write_count'],
                    item['read_bytes'], item['write_bytes'],
                    item['read_time_ms'], item['write_time_ms'],
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing disk I/O: {e}")
            return False
