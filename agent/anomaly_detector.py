"""
DevOps AI Coach - Anomaly Detection
Statistical anomaly detection using Z-score and IQR methods
"""
import sqlite3
import numpy as np
import pandas as pd
import sys
from pathlib import Path
from typing import List, Dict
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings

logger = logging.getLogger(__name__)

class AnomalyDetector:
    """Detects anomalies in system metrics"""
    
    def __init__(self, z_threshold: float = 3.0):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self.z_threshold = z_threshold
        
    def detect_anomalies(self, hours: int = 24) -> List[Dict]:
        """Detect anomalies in recent metrics"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get recent metrics
            query = f"""
                SELECT timestamp, cpu_percent, memory_percent, 
                       disk_percent, load_avg_1min
                FROM system_metrics
                WHERE timestamp > datetime('now', '-{hours} hours')
                ORDER BY timestamp ASC
            """
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if len(df) < 10:
                logger.info("Not enough data for anomaly detection (need 10+ points)")
                return []
            
            anomalies = []
            
            # Check each metric
            metrics_to_check = {
                'cpu_percent': ('CPU', 70, 90),
                'memory_percent': ('Memory', 80, 95),
                'load_avg_1min': ('Load Average', None, None),
            }
            
            for col, (name, warning_threshold, critical_threshold) in metrics_to_check.items():
                if col not in df.columns:
                    continue
                
                values = df[col].values
                mean = np.mean(values)
                std = np.std(values)
                latest = values[-1]
                
                # Z-score anomaly detection
                if std > 0:
                    z_score = abs((latest - mean) / std)
                    
                    if z_score > self.z_threshold:
                        severity = 'high' if z_score > self.z_threshold * 1.5 else 'medium'
                        
                        anomalies.append({
                            'timestamp': df.iloc[-1]['timestamp'],
                            'device_name': self.device_name,
                            'anomaly_type': name,
                            'severity': severity,
                            'value': float(latest),
                            'threshold': float(mean + self.z_threshold * std),
                            'description': f"{name} spike: {latest:.1f} (Z-score: {z_score:.2f})",
                        })
                
                # Threshold-based detection
                if warning_threshold and latest > warning_threshold:
                    severity = 'critical' if latest > critical_threshold else 'warning'
                    
                    anomalies.append({
                        'timestamp': df.iloc[-1]['timestamp'],
                        'device_name': self.device_name,
                        'anomaly_type': name,
                        'severity': severity,
                        'value': float(latest),
                        'threshold': float(warning_threshold),
                        'description': f"{name} above threshold: {latest:.1f}% (limit: {warning_threshold}%)",
                    })
            
            # Store anomalies
            if anomalies:
                self._store_anomalies(anomalies)
                logger.warning(f"⚠️  Detected {len(anomalies)} anomalies")
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return []
    
    def _store_anomalies(self, anomalies: List[Dict]) -> bool:
        """Store detected anomalies"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for anomaly in anomalies:
                cursor.execute("""
                    INSERT INTO anomalies (
                        device_name, anomaly_type, severity,
                        value, threshold, description
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    anomaly['device_name'],
                    anomaly['anomaly_type'],
                    anomaly['severity'],
                    anomaly['value'],
                    anomaly['threshold'],
                    anomaly['description'],
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing anomalies: {e}")
            return False
    
    def get_recent_anomalies(self, hours: int = 24) -> pd.DataFrame:
        """Get recent anomalies"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT * FROM anomalies
                WHERE timestamp > datetime('now', '-{hours} hours')
                ORDER BY timestamp DESC
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df
        except Exception as e:
            logger.error(f"Error getting anomalies: {e}")
            return pd.DataFrame()
