"""
DevOps AI Coach - Resource Usage Predictor
Predict future CPU/Memory usage using simple forecasting
"""
import sqlite3
import pandas as pd
import numpy as np
import sys
from pathlib import Path
from typing import Dict, List
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings

logger = logging.getLogger(__name__)

class ResourcePredictor:
    """Predict future resource usage"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self._create_table()
    
    def _create_table(self):
        """Create predictions table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    metric_name TEXT,
                    current_value REAL,
                    predicted_value REAL,
                    prediction_horizon_minutes INTEGER,
                    confidence REAL
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON predictions(timestamp)")
            
            conn.commit()
            conn.close()
            logger.info("✓ Predictions table created")
        except Exception as e:
            logger.error(f"Error creating predictions table: {e}")
    
    def predict_resources(self, hours_back: int = 6, horizon_minutes: int = 60) -> List[Dict]:
        """Predict resource usage for next hour"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get historical data
            query = f"""
                SELECT timestamp, cpu_percent, memory_percent, load_avg_1min
                FROM system_metrics
                WHERE timestamp > datetime('now', '-{hours_back} hours')
                ORDER BY timestamp ASC
            """
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if len(df) < 10:
                logger.info("Not enough data for prediction (need 10+ points)")
                return []
            
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            predictions = []
            
            # Predict each metric
            for metric in ['cpu_percent', 'memory_percent', 'load_avg_1min']:
                prediction = self._simple_forecast(df[metric].values)
                
                predictions.append({
                    'device_name': self.device_name,
                    'metric_name': metric,
                    'current_value': float(df[metric].iloc[-1]),
                    'predicted_value': float(prediction),
                    'prediction_horizon_minutes': horizon_minutes,
                    'confidence': self._calculate_confidence(df[metric].values),
                })
            
            # Store predictions
            self._store_predictions(predictions)
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error predicting resources: {e}")
            return []
    
    def _simple_forecast(self, data: np.ndarray) -> float:
        """Simple moving average forecast"""
        # Use last 5 points for trend
        if len(data) >= 5:
            recent = data[-5:]
            # Linear extrapolation
            trend = np.mean(np.diff(recent))
            prediction = data[-1] + trend
            return max(0, min(100, prediction))  # Clamp 0-100
        else:
            return data[-1]
    
    def _calculate_confidence(self, data: np.ndarray) -> float:
        """Calculate prediction confidence based on data stability"""
        if len(data) < 5:
            return 0.5
        
        # Lower variance = higher confidence
        std = np.std(data[-10:])
        
        if std < 5:
            return 0.95
        elif std < 10:
            return 0.85
        elif std < 20:
            return 0.70
        else:
            return 0.50
    
    def _store_predictions(self, predictions: List[Dict]) -> bool:
        """Store predictions in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for pred in predictions:
                cursor.execute("""
                    INSERT INTO predictions (
                        device_name, metric_name, current_value,
                        predicted_value, prediction_horizon_minutes, confidence
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    pred['device_name'],
                    pred['metric_name'],
                    pred['current_value'],
                    pred['predicted_value'],
                    pred['prediction_horizon_minutes'],
                    pred['confidence'],
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing predictions: {e}")
            return False
