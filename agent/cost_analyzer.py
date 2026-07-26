"""
DevOps AI Coach - Cost Analysis
Calculates virtual cloud costs from metrics
"""
import sqlite3
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict
import logging

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings, config

logger = logging.getLogger(__name__)

class CostAnalyzer:
    """Analyzes and calculates resource costs"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        
        cost_config = config.get('cost_analysis', {})
        self.cpu_per_hour = cost_config.get('cpu_per_hour_usd', 0.05)
        self.memory_per_gb_hour = cost_config.get('memory_gb_per_hour_usd', 0.01)
        
        logger.info(f"Cost analyzer initialized")
    
    def analyze_current_cost(self) -> Dict:
        """Calculate current hourly cost"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM system_metrics
                ORDER BY timestamp DESC
                LIMIT 1
            """)
            metrics_row = cursor.fetchone()
            
            if not metrics_row:
                conn.close()
                return self._empty_cost_result()
            
            metrics = dict(metrics_row)
            
            cursor.execute("""
                SELECT process_name, 
                       AVG(cpu_percent) as avg_cpu
                FROM process_data
                WHERE timestamp > datetime('now', '-10 minutes')
                GROUP BY process_name
                ORDER BY avg_cpu DESC
                LIMIT 1
            """)
            
            top_proc = cursor.fetchone()
            conn.close()
            
            cpu_count = metrics['cpu_count'] or 1
            cpu_usage_fraction = (metrics['cpu_percent'] / 100) * cpu_count
            memory_gb = metrics['memory_mb'] / 1024
            
            cpu_cost = cpu_usage_fraction * self.cpu_per_hour
            memory_cost = memory_gb * self.memory_per_gb_hour
            hourly_cost = cpu_cost + memory_cost
            
            breakdown = {
                'cpu_cost': round(cpu_cost, 6),
                'memory_cost': round(memory_cost, 6),
            }
            
            result = {
                'device_name': self.device_name,
                'cpu_hours': cpu_usage_fraction,
                'memory_hours': memory_gb,
                'estimated_hourly_usd': hourly_cost,
                'estimated_daily_usd': hourly_cost * 24,
                'main_consumer_process': top_proc['process_name'] if top_proc else 'unknown',
                'breakdown': json.dumps(breakdown),
            }
            
            self._store_cost_analysis(result)
            return result
        
        except Exception as e:
            logger.error(f"Error analyzing cost: {e}")
            return self._empty_cost_result()
    
    def _store_cost_analysis(self, result: Dict) -> bool:
        """Store cost analysis"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO cost_analysis (
                    device_name, cpu_hours, memory_hours,
                    estimated_hourly_usd, estimated_daily_usd,
                    main_consumer_process, breakdown
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                result['device_name'],
                result['cpu_hours'],
                result['memory_hours'],
                result['estimated_hourly_usd'],
                result['estimated_daily_usd'],
                result['main_consumer_process'],
                result['breakdown'],
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing cost: {e}")
            return False
    
    def _empty_cost_result(self) -> Dict:
        """Return empty cost result"""
        return {
            'device_name': self.device_name,
            'cpu_hours': 0,
            'memory_hours': 0,
            'estimated_hourly_usd': 0,
            'estimated_daily_usd': 0,
            'main_consumer_process': 'unknown',
            'breakdown': '{}',
        }
