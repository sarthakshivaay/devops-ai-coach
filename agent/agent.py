"""
DevOps AI Coach - Main Agent v5.0 - Production Ready
Full-featured monitoring with reports, alerts, and auto-remediation
"""
import time
import logging
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from config.database import init_database
from agent.metrics_collector import MetricsCollector
from agent.cost_analyzer import CostAnalyzer
from agent.alert_notifier import AlertNotifier
from agent.anomaly_detector import AnomalyDetector
from agent.insights_generator import InsightsGenerator
from agent.network_monitor import NetworkMonitor
from agent.hardware_monitor import HardwareMonitor
from agent.performance_scorer import PerformanceScorer
from agent.predictor import ResourcePredictor
from agent.report_generator import ReportGenerator
from agent.alert_manager import AlertManager
from agent.auto_remediation import AutoRemediation
from utils.alert_store import create_alert

# Setup logging
log_dir = Path(settings.log_file).parent
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=settings.log_level,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.log_file),
        logging.StreamHandler(),
    ]
)
logger = logging.getLogger(__name__)


class DevOpsAICoach:
    """Main agent class - Production ready v5.0"""
    
    def __init__(self):
        logger.info("=" * 70)
        logger.info("🤖 DevOps AI Coach v5.0 Starting (Production Ready)")
        logger.info("=" * 70)
        
        # Core modules
        self.metrics_collector = MetricsCollector()
        self.cost_analyzer = CostAnalyzer()
        self.anomaly_detector = AnomalyDetector()
        self.insights_generator = InsightsGenerator()
        
        # Advanced modules
        self.network_monitor = NetworkMonitor()
        self.hardware_monitor = HardwareMonitor()
        self.performance_scorer = PerformanceScorer()
        self.predictor = ResourcePredictor()
        
        # New modules
        self.report_generator = ReportGenerator()
        self.alert_notifier = AlertNotifier()
        self.auto_remediation = AutoRemediation()
        
        self.running = True
        
        logger.info(f"✓ Device: {settings.device_name}")
        logger.info(f"✓ Database: {settings.db_path}")
        logger.info(f"✓ AI Features: {'Enabled' if self.insights_generator.llm.is_available() else 'Disabled'}")
        logger.info(f"✓ Reports: Enabled (./reports/)")
        logger.info(f"✓ Alerts: {'Enabled' if self.alert_notifier.is_enabled else 'Disabled'}")
        logger.info(f"✓ Auto-Remediation: {'Enabled' if self.auto_remediation.enabled else 'Disabled (DRY RUN)'}")

    def run(self, mode: str = "once"):
        """Run the agent in specified mode"""
        try:
            if mode == "once":
                self._collect_once()
            elif mode == "continuous":
                self._collect_continuous()
            elif mode == "insights":
                self._show_insights()
            elif mode == "ask":
                self._interactive_qa()
            elif mode == "score":
                self._show_performance_score()
            elif mode == "predict":
                self._show_predictions()
            elif mode == "report":
                self._generate_reports()
            elif mode == "alert-test":
                self._test_alerts()
            else:
                logger.error(f"Unknown mode: {mode}")
                print("Usage: python agent/agent.py [mode]")
                print()
                print("  once       - Single collection")
                print("  continuous - Continuous monitoring")
                print("  insights   - Show AI insights")
                print("  ask        - Interactive Q&A")
                print("  score      - Performance score")
                print("  predict    - Resource predictions")
                print("  report     - Generate all reports")
                print("  alert-test - Test alert system")
                sys.exit(1)
                
        except KeyboardInterrupt:
            logger.info("Stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {e}", exc_info=True)
            sys.exit(1)

    def _collect_once(self):
        """Single collection with all features"""
        logger.info("Single collection mode - Production")
        
        # Core metrics
        metrics = self.metrics_collector.collect_system_metrics()
        if metrics:
            self.metrics_collector.store_metrics(metrics)
            logger.info(f"✓ CPU: {metrics['cpu_percent']:.1f}%, Mem: {metrics['memory_percent']:.1f}%")
            
        processes = self.metrics_collector.collect_process_metrics()
        if processes:
            self.metrics_collector.store_processes(processes)
            logger.info(f"✓ {len(processes)} processes")
        
        # Network & Hardware
        net_io = self.network_monitor.collect_network_io()
        connections = self.network_monitor.collect_connections()
        battery = self.hardware_monitor.collect_battery()
        disk_io = self.hardware_monitor.collect_disk_io()
        
        if net_io:
            self.network_monitor.store_network_io(net_io)
        if connections:
            self.network_monitor.store_connections(connections)
        if battery:
            self.hardware_monitor.store_battery(battery)
            logger.info(f"✓ Battery: {battery['percent']}%")
        if disk_io:
            self.hardware_monitor.store_disk_io(disk_io)
        
        # Analytics
        cost = self.cost_analyzer.analyze_current_cost()
        logger.info(f"✓ Cost: ${cost['estimated_hourly_usd']:.4f}/hr")
        
        # Anomalies & Alerts
        anomalies = self.anomaly_detector.detect_anomalies(hours=1)
        
        if anomalies:
            logger.warning(f"⚠️ {len(anomalies)} anomalies detected")
            first = anomalies[0]
            try:
                create_alert(
                    source="anomaly",
                    metric_type=first.get("anomaly_type", "unknown"),
                    severity=first.get("severity", "warning"),
                    title=f"Anomaly: {first.get('anomaly_type', 'unknown')}",
                    message=first.get("description", ""),
                    context=first,
                )
            except Exception as e:
                logger.error(f"Failed to store anomaly alert (once): {e}")
        
        # Send alert for latest anomaly (existing behavior kept)
        if anomalies:
            latest = anomalies[0]
            self.alert_notifier.send_alert(
                subject=f"Anomaly: {latest.get('anomaly_type', 'unknown')}",
                message=latest.get("description", ""),
                severity=latest.get("severity", "warning"),
                context=latest,
            )
        
        # Performance & Predictions
        perf_score = self.performance_scorer.calculate_score(hours=1)
        logger.info(f"✓ Performance: {perf_score['overall_score']:.1f}/100 ({perf_score['grade']})")
        
        if perf_score['overall_score'] < 70:
            self.alert_notifier.send_performance_alert(perf_score)
        
        predictions = self.predictor.predict_resources(hours_back=6, horizon_minutes=60)
        if predictions:
            logger.info(f"✓ {len(predictions)} predictions generated")
        
        # Auto-remediation
        remediation_actions = self.auto_remediation.check_and_remediate()
        if remediation_actions:
            logger.info(f"✓ {len(remediation_actions)} remediation actions")
        
        logger.info("=" * 70)
        logger.info("✨ Production collection complete!")
        logger.info("=" * 70)

    def _collect_continuous(self):
        """Continuous production monitoring"""
        interval = settings.collection_interval
        logger.info(f"📊 Continuous mode - Production (interval: {interval}s)")
        logger.info("Features: Monitoring, Alerts, Auto-Remediation, Reports")
        logger.info("Press Ctrl+C to stop\n")
        
        iteration = 0
        last_report_time = datetime.now()
        
        while self.running:
            iteration += 1
            timestamp = datetime.now().strftime("%H:%M:%S")
            logger.info(f"[{iteration}] {timestamp}")
            
            try:
                # Core metrics
                metrics = self.metrics_collector.collect_system_metrics()
                if metrics:
                    self.metrics_collector.store_metrics(metrics)
                    logger.info(f"  CPU: {metrics['cpu_percent']:.1f}% | Mem: {metrics['memory_percent']:.1f}%")
                
                processes = self.metrics_collector.collect_process_metrics()
                if processes:
                    self.metrics_collector.store_processes(processes)
                
                # Network (every iteration)
                net_io = self.network_monitor.collect_network_io()
                connections = self.network_monitor.collect_connections()
                if net_io:
                    self.network_monitor.store_network_io(net_io)
                if connections:
                    self.network_monitor.store_connections(connections)
                
                # Hardware (every 3rd)
                if iteration % 3 == 0:
                    battery = self.hardware_monitor.collect_battery()
                    disk_io = self.hardware_monitor.collect_disk_io()
                    if battery:
                        self.hardware_monitor.store_battery(battery)
                    if disk_io:
                        self.hardware_monitor.store_disk_io(disk_io)
                
                # Cost analysis
                cost = self.cost_analyzer.analyze_current_cost()
                logger.info(f"  💰 ${cost['estimated_hourly_usd']:.4f}/hr")
                
                # Anomaly detection & alerts
                anomalies = self.anomaly_detector.detect_anomalies(hours=1)
                
                if anomalies:
                    logger.warning(f"  ⚠️ {len(anomalies)} anomalies!")
                    first = anomalies[0]
                    try:
                        create_alert(
                            source="anomaly",
                            metric_type=first.get("anomaly_type", "unknown"),
                            severity=first.get("severity", "warning"),
                            title=f"Anomaly: {first.get('anomaly_type', 'unknown')}",
                            message=first.get("description", ""),
                            context=first,
                        )
                    except Exception as e:
                        logger.error(f"Failed to store anomaly alert (continuous): {e}")
                
                # Alert on new anomalies (existing behavior kept)
                for anomaly in anomalies[:1]:  # Alert on first
                    self.alert_notifier.send_alert(
                        subject=f"Anomaly: {anomaly.get('anomaly_type', 'unknown')}",
                        message=anomaly.get("description", ""),
                        severity=anomaly.get("severity", "warning"),
                        context=anomaly,
                    )
                
                # Performance scoring (every 5 iterations)
                if iteration % 5 == 0:
                    perf_score = self.performance_scorer.calculate_score(hours=1)
                    logger.info(f"  📊 Score: {perf_score['overall_score']:.1f}/100 ({perf_score['grade']})")
                    
                    if perf_score['overall_score'] < 70:
                        self.alert_notifier.send_performance_alert(perf_score)
                
                # Predictions & AI insights (every 10 iterations)
                if iteration % 10 == 0:
                    predictions = self.predictor.predict_resources(hours_back=6, horizon_minutes=60)
                    
                    if self.insights_generator.llm.is_available():
                        logger.info("  🤖 Generating AI insights...")
                        summary = self.insights_generator.generate_system_summary(hours=1)
                        logger.info(f"  💡 {summary[:100]}...")
                
                # Auto-remediation (every iteration)
                remediation_actions = self.auto_remediation.check_and_remediate()
                if remediation_actions:
                    logger.warning(f"  🔧 Remediation: {len(remediation_actions)} actions")
                
                # Daily report (check every hour)
                if (datetime.now() - last_report_time).total_seconds() > 3600:
                    logger.info("  📊 Generating hourly report...")
                    summary = self.report_generator.generate_summary_report(hours=1)
                    # # pass  # daily digest disabled
                    last_report_time = datetime.now()
                
                logger.info(f"  ⏳ Next in {interval}s...\n")
                time.sleep(interval)
                
            except Exception as e:
                logger.error(f"Error in iteration {iteration}: {e}")
                time.sleep(interval)

    def _generate_reports(self):
        """Generate all reports"""
        logger.info("📊 Generating comprehensive reports...")
        
        # Summary report
        summary = self.report_generator.generate_summary_report(hours=24)
        print(summary)
        
        # JSON report
        json_report = self.report_generator.generate_json_report(hours=24)
        logger.info(f"JSON report: {json_report.get('generated_at', 'N/A')}")
        
        # CSV exports
        csv_files = self.report_generator.generate_csv_export(hours=24)
        logger.info(f"CSV files: {', '.join(csv_files.keys())}")
        
        print("=" * 70)
        print("✅ All reports generated successfully!")
        print(f"📂 Location: ./reports/")
        print("=" * 70)

    def _test_alerts(self):
        """Test alert system"""
        logger.info("Testing alert system...")
        
        # Send test alert
        self.alert_notifier.send_alert({
            'alert_type': 'test',
            'message': 'Test alert from DevOps AI Coach - All systems operational!',
            'context': {
                'device_name': settings.device_name,
                'cpu_usage': 25,
                'memory_usage': 60,
                'disk_usage': 45,
                'timestamp': datetime.now().isoformat()
            }
        })
        
        print("=" * 70)
        print("✅ Test alert sent!")
        print("Check your configured channels (email/Slack/Discord)")
        print("=" * 70)

    def _show_insights(self):
        """Show AI-generated insights"""
        logger.info("Generating system insights...")
        
        summary = self.insights_generator.generate_system_summary(hours=24)
        
        print("=" * 70)
        print("AI SYSTEM INSIGHTS (Last 24 hours)")
        print("=" * 70)
        print(summary)
        print("=" * 70)

    def _show_performance_score(self):
        """Show performance score"""
        logger.info("Calculating performance score...")
        
        score = self.performance_scorer.calculate_score(hours=24)
        
        print("=" * 70)
        print("SYSTEM PERFORMANCE SCORE")
        print("=" * 70)
        print(f"Overall Score: {score['overall_score']:.1f}/100")
        print(f"Grade: {score['grade']}")
        print()
        print(f"  CPU:       {score['cpu_score']:.1f}/100")
        print(f"  Memory:    {score['memory_score']:.1f}/100")
        print(f"  Disk:      {score['disk_score']:.1f}/100")
        print(f"  Network:   {score['network_score']:.1f}/100")
        print(f"  Stability: {score['stability_score']:.1f}/100")
        print()
        print(f"💡 {score['recommendations']}")
        print("=" * 70)

    def _show_predictions(self):
        """Show resource predictions"""
        logger.info("Generating predictions...")
        
        predictions = self.predictor.predict_resources(hours_back=12, horizon_minutes=60)
        
        print("=" * 70)
        print("RESOURCE USAGE PREDICTIONS (Next 60 minutes)")
        print("=" * 70)
        
        for pred in predictions:
            print(f"{pred['metric_name'].upper()}:")
            print(f"  Current:   {pred['current_value']:.1f}")
            print(f"  Predicted: {pred['predicted_value']:.1f}")
            print(f"  Change:    {pred['predicted_value'] - pred['current_value']:.1f}")
            print(f"  Confidence: {pred['confidence']*100:.0f}%")
        
        print("=" * 70)

    def _interactive_qa(self):
        """Interactive Q&A mode"""
        logger.info("Interactive Q&A Mode")
        
        print("=" * 70)
        print("DevOps AI Coach - Interactive Mode")
        print("=" * 70)
        print("Ask questions about your system (type 'exit' to quit)")
        print("=" * 70)
        
        while True:
            try:
                question = input("\nYou: ").strip()
                
                if question.lower() in ['exit', 'quit', 'q']:
                    print("Goodbye!")
                    break
                
                if not question:
                    continue
                
                print("AI: ", end='', flush=True)
                answer = self.insights_generator.answer_question(question)
                print(answer)
                
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break


def main():
    """Main entry point"""
    init_database()
    
    agent = DevOpsAICoach()
    mode = sys.argv[1] if len(sys.argv) > 1 else "once"
    agent.run(mode=mode)


if __name__ == "__main__":
    main()
