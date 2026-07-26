"""
DevOps AI Coach - Report Generator
Generate PDF/JSON/CSV reports
"""
import sqlite3
import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path
import sys
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generate comprehensive system reports"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self.report_dir = Path("./reports")
        self.report_dir.mkdir(exist_ok=True)
    
    def generate_json_report(self, hours: int = 24) -> dict:
        """Generate JSON report with all metrics"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get metrics
            metrics_query = f"""
                SELECT * FROM system_metrics
                WHERE timestamp > datetime('now', '-{hours} hours')
                ORDER BY timestamp DESC
            """
            metrics_df = pd.read_sql_query(metrics_query, conn)
            
            # Get performance scores
            scores_query = f"""
                SELECT * FROM performance_scores
                WHERE timestamp > datetime('now', '-{hours} hours')
                ORDER BY timestamp DESC
                LIMIT 1
            """
            scores_df = pd.read_sql_query(scores_query, conn)
            
            # Get predictions
            predictions_query = f"""
                SELECT * FROM predictions
                WHERE timestamp > datetime('now', '-{hours} hours')
                ORDER BY timestamp DESC
                LIMIT 10
            """
            predictions_df = pd.read_sql_query(predictions_query, conn)
            
            # Get anomalies
            anomalies_query = f"""
                SELECT * FROM anomalies
                WHERE timestamp > datetime('now', '-{hours} hours')
                ORDER BY timestamp DESC
            """
            anomalies_df = pd.read_sql_query(anomalies_query, conn)
            
            conn.close()
            
            # Build report
            report = {
                'generated_at': datetime.now().isoformat(),
                'device_name': self.device_name,
                'time_period_hours': hours,
                'summary': {
                    'total_metrics': len(metrics_df),
                    'total_anomalies': len(anomalies_df),
                    'latest_score': scores_df.to_dict('records')[0] if not scores_df.empty else None,
                },
                'metrics': {
                    'avg_cpu': float(metrics_df['cpu_percent'].mean()) if not metrics_df.empty else 0,
                    'max_cpu': float(metrics_df['cpu_percent'].max()) if not metrics_df.empty else 0,
                    'avg_memory': float(metrics_df['memory_percent'].mean()) if not metrics_df.empty else 0,
                    'max_memory': float(metrics_df['memory_percent'].max()) if not metrics_df.empty else 0,
                    'avg_load': float(metrics_df['load_avg_1min'].mean()) if not metrics_df.empty else 0,
                },
                'predictions': predictions_df.to_dict('records') if not predictions_df.empty else [],
                'anomalies': anomalies_df.to_dict('records') if not anomalies_df.empty else [],
                'latest_metrics': metrics_df.head(10).to_dict('records') if not metrics_df.empty else [],
            }
            
            # Save to file
            filename = f"report_{self.device_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = self.report_dir / filename
            
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"✓ JSON report saved: {filepath}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating JSON report: {e}")
            return {}
    
    def generate_csv_export(self, hours: int = 24) -> dict:
        """Export all data to CSV files"""
        try:
            conn = sqlite3.connect(self.db_path)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            files = {}
            
            # Export metrics
            metrics_df = pd.read_sql_query(
                f"SELECT * FROM system_metrics WHERE timestamp > datetime('now', '-{hours} hours')",
                conn
            )
            if not metrics_df.empty:
                filepath = self.report_dir / f"metrics_{timestamp}.csv"
                metrics_df.to_csv(filepath, index=False)
                files['metrics'] = str(filepath)
                logger.info(f"✓ Metrics exported: {filepath}")
            
            # Export processes
            processes_df = pd.read_sql_query(
                f"SELECT * FROM process_data WHERE timestamp > datetime('now', '-{hours} hours')",
                conn
            )
            if not processes_df.empty:
                filepath = self.report_dir / f"processes_{timestamp}.csv"
                processes_df.to_csv(filepath, index=False)
                files['processes'] = str(filepath)
                logger.info(f"✓ Processes exported: {filepath}")
            
            # Export anomalies
            anomalies_df = pd.read_sql_query(
                f"SELECT * FROM anomalies WHERE timestamp > datetime('now', '-{hours} hours')",
                conn
            )
            if not anomalies_df.empty:
                filepath = self.report_dir / f"anomalies_{timestamp}.csv"
                anomalies_df.to_csv(filepath, index=False)
                files['anomalies'] = str(filepath)
                logger.info(f"✓ Anomalies exported: {filepath}")
            
            # Export performance scores
            scores_df = pd.read_sql_query(
                f"SELECT * FROM performance_scores WHERE timestamp > datetime('now', '-{hours} hours')",
                conn
            )
            if not scores_df.empty:
                filepath = self.report_dir / f"performance_{timestamp}.csv"
                scores_df.to_csv(filepath, index=False)
                files['performance'] = str(filepath)
                logger.info(f"✓ Performance scores exported: {filepath}")
            
            conn.close()
            return files
            
        except Exception as e:
            logger.error(f"Error generating CSV exports: {e}")
            return {}
    
    def generate_summary_report(self, hours: int = 24) -> str:
        """Generate text summary report"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get latest metrics
            metrics_df = pd.read_sql_query(
                f"SELECT * FROM system_metrics WHERE timestamp > datetime('now', '-{hours} hours')",
                conn
            )
            
            # Get latest score
            score_df = pd.read_sql_query(
                "SELECT * FROM performance_scores ORDER BY timestamp DESC LIMIT 1",
                conn
            )
            
            # Get anomalies
            anomalies_df = pd.read_sql_query(
                f"SELECT * FROM anomalies WHERE timestamp > datetime('now', '-{hours} hours')",
                conn
            )
            
            conn.close()
            
            # Build summary
            summary = f"""
╔══════════════════════════════════════════════════════════════╗
║          DEVOPS AI COACH - SYSTEM REPORT                     ║
╚══════════════════════════════════════════════════════════════╝

Device: {self.device_name}
Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Time Period: Last {hours} hours

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 PERFORMANCE SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            
            if not score_df.empty:
                score = score_df.iloc[0]
                summary += f"""
Overall Score:    {score['overall_score']:.1f}/100 (Grade: {score['grade']})
CPU Score:        {score['cpu_score']:.1f}/100
Memory Score:     {score['memory_score']:.1f}/100
Disk Score:       {score['disk_score']:.1f}/100
Stability Score:  {score['stability_score']:.1f}/100

Recommendations:  {score['recommendations']}
"""
            
            summary += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 RESOURCE USAGE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            
            if not metrics_df.empty:
                summary += f"""
CPU Usage:
  Average:  {metrics_df['cpu_percent'].mean():.1f}%
  Maximum:  {metrics_df['cpu_percent'].max():.1f}%
  Minimum:  {metrics_df['cpu_percent'].min():.1f}%

Memory Usage:
  Average:  {metrics_df['memory_percent'].mean():.1f}%
  Maximum:  {metrics_df['memory_percent'].max():.1f}%
  Minimum:  {metrics_df['memory_percent'].min():.1f}%

Load Average:
  Average:  {metrics_df['load_avg_1min'].mean():.2f}
  Maximum:  {metrics_df['load_avg_1min'].max():.2f}

Data Points:  {len(metrics_df)} metrics collected
"""
            
            summary += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  ANOMALIES DETECTED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Total Anomalies: {len(anomalies_df)}
"""
            
            if not anomalies_df.empty:
                severity_counts = anomalies_df['severity'].value_counts()
                for severity, count in severity_counts.items():
                    summary += f"  {severity.upper()}: {count}\n"
                
                summary += "\nRecent Anomalies:\n"
                for _, anomaly in anomalies_df.head(5).iterrows():
                    summary += f"  • {anomaly['description']} ({anomaly['severity']})\n"
            else:
                summary += "  ✓ No anomalies detected - system running smoothly!\n"
            
            summary += """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Generated by DevOps AI Coach v4.0
https://github.com/YOUR_USERNAME/devops-ai-coach
"""
            
            # Save to file
            filename = f"summary_{self.device_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            filepath = self.report_dir / filename
            
            with open(filepath, 'w') as f:
                f.write(summary)
            
            logger.info(f"✓ Summary report saved: {filepath}")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary report: {e}")
            return ""
