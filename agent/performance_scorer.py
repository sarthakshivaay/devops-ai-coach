"""
DevOps AI Coach - Performance Scoring
Calculate system health score (0-100)
"""
import sqlite3
import numpy as np
import sys
from pathlib import Path
from typing import Dict
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings

logger = logging.getLogger(__name__)

class PerformanceScorer:
    """Calculate comprehensive system performance score"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self._create_table()
    
    def _create_table(self):
        """Create performance scores table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS performance_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    device_name TEXT NOT NULL,
                    overall_score REAL,
                    cpu_score REAL,
                    memory_score REAL,
                    disk_score REAL,
                    network_score REAL,
                    stability_score REAL,
                    grade TEXT,
                    recommendations TEXT
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_timestamp ON performance_scores(timestamp)")
            
            conn.commit()
            conn.close()
            logger.info("✓ Performance scoring table created")
        except Exception as e:
            logger.error(f"Error creating performance table: {e}")
    
    def calculate_score(self, hours: int = 1) -> Dict:
        """Calculate comprehensive performance score"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get recent metrics
            cursor.execute(f"""
                SELECT 
                    AVG(cpu_percent) as avg_cpu,
                    MAX(cpu_percent) as max_cpu,
                    AVG(memory_percent) as avg_mem,
                    MAX(memory_percent) as max_mem,
                    AVG(disk_percent) as avg_disk,
                    AVG(load_avg_1min) as avg_load,
                    COUNT(*) as data_points
                FROM system_metrics
                WHERE timestamp > datetime('now', '-{hours} hours')
            """)
            
            metrics = cursor.fetchone()
            conn.close()
            
            if not metrics or metrics[6] < 5:  # Need at least 5 data points
                return self._default_score()
            
            avg_cpu, max_cpu, avg_mem, max_mem, avg_disk, avg_load, _ = metrics
            
            # Score components (0-100 each)
            cpu_score = self._score_cpu(avg_cpu, max_cpu)
            memory_score = self._score_memory(avg_mem, max_mem)
            disk_score = self._score_disk(avg_disk)
            network_score = self._score_network()
            stability_score = self._score_stability(avg_cpu, avg_mem)
            
            # Weighted overall score
            overall_score = (
                cpu_score * 0.25 +
                memory_score * 0.25 +
                disk_score * 0.15 +
                network_score * 0.15 +
                stability_score * 0.20
            )
            
            # Grade
            grade = self._calculate_grade(overall_score)
            
            # Recommendations
            recommendations = self._generate_recommendations(
                cpu_score, memory_score, disk_score, overall_score
            )
            
            result = {
                'device_name': self.device_name,
                'overall_score': round(overall_score, 2),
                'cpu_score': round(cpu_score, 2),
                'memory_score': round(memory_score, 2),
                'disk_score': round(disk_score, 2),
                'network_score': round(network_score, 2),
                'stability_score': round(stability_score, 2),
                'grade': grade,
                'recommendations': recommendations,
            }
            
            self._store_score(result)
            return result
            
        except Exception as e:
            logger.error(f"Error calculating performance score: {e}")
            return self._default_score()
    
    def _score_cpu(self, avg_cpu: float, max_cpu: float) -> float:
        """Score CPU performance (0-100)"""
        # Lower is better
        score = 100
        
        if avg_cpu > 70:
            score -= 30
        elif avg_cpu > 50:
            score -= 15
        elif avg_cpu > 30:
            score -= 5
        
        if max_cpu > 90:
            score -= 20
        elif max_cpu > 75:
            score -= 10
        
        return max(0, score)
    
    def _score_memory(self, avg_mem: float, max_mem: float) -> float:
        """Score memory performance (0-100)"""
        score = 100
        
        if avg_mem > 85:
            score -= 40
        elif avg_mem > 70:
            score -= 20
        elif avg_mem > 60:
            score -= 10
        
        if max_mem > 95:
            score -= 20
        elif max_mem > 85:
            score -= 10
        
        return max(0, score)
    
    def _score_disk(self, avg_disk: float) -> float:
        """Score disk usage (0-100)"""
        score = 100
        
        if avg_disk > 90:
            score -= 40
        elif avg_disk > 80:
            score -= 20
        elif avg_disk > 70:
            score -= 10
        
        return max(0, score)
    
    def _score_network(self) -> float:
        """Score network health (0-100)"""
        # Placeholder - could check for errors, drops
        return 95.0
    
    def _score_stability(self, avg_cpu: float, avg_mem: float) -> float:
        """Score system stability (0-100)"""
        # Check if resources are stable (not spiking)
        score = 100
        
        if avg_cpu < 20 and avg_mem < 70:
            score = 100  # Excellent stability
        elif avg_cpu < 40 and avg_mem < 80:
            score = 85   # Good stability
        else:
            score = 70   # Fair stability
        
        return score
    
    def _calculate_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A+"
        elif score >= 85:
            return "A"
        elif score >= 80:
            return "B+"
        elif score >= 75:
            return "B"
        elif score >= 70:
            return "C+"
        elif score >= 65:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"
    
    def _generate_recommendations(self, cpu: float, mem: float, disk: float, overall: float) -> str:
        """Generate actionable recommendations"""
        recommendations = []
        
        if cpu < 70:
            recommendations.append("CPU usage high - consider closing background apps")
        
        if mem < 60:
            recommendations.append("Memory pressure - restart memory-intensive apps")
        
        if disk < 80:
            recommendations.append("Disk space low - clean up unused files")
        
        if overall < 70:
            recommendations.append("System performance degraded - consider restart")
        
        if not recommendations:
            recommendations.append("System performing optimally")
        
        return " | ".join(recommendations)
    
    def _default_score(self) -> Dict:
        """Return default score when insufficient data"""
        return {
            'device_name': self.device_name,
            'overall_score': 0.0,
            'cpu_score': 0.0,
            'memory_score': 0.0,
            'disk_score': 0.0,
            'network_score': 0.0,
            'stability_score': 0.0,
            'grade': 'N/A',
            'recommendations': 'Insufficient data for scoring',
        }
    
    def _store_score(self, score: Dict) -> bool:
        """Store performance score"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO performance_scores (
                    device_name, overall_score, cpu_score, memory_score,
                    disk_score, network_score, stability_score,
                    grade, recommendations
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                score['device_name'],
                score['overall_score'],
                score['cpu_score'],
                score['memory_score'],
                score['disk_score'],
                score['network_score'],
                score['stability_score'],
                score['grade'],
                score['recommendations'],
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error storing score: {e}")
            return False
