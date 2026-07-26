"""
DevOps AI Coach - AI Insights Generator
Uses Groq to generate intelligent insights from metrics
"""
import sqlite3
import pandas as pd
import sys
from pathlib import Path
from typing import Dict, Optional
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import settings
from agent.groq_client import GroqLLMClient

logger = logging.getLogger(__name__)

class InsightsGenerator:
    """Generate AI-powered insights from system metrics"""
    
    def __init__(self):
        self.db_path = settings.db_path
        self.device_name = settings.device_name
        self.llm = GroqLLMClient()
    
    def generate_system_summary(self, hours: int = 1) -> str:
        """Generate AI summary of system state"""
        
        if not self.llm.is_available():
            return "⚠️  LLM not available. Set GROQ_API_KEY for AI insights."
        
        try:
            # Get recent metrics
            metrics_summary = self._get_metrics_summary(hours)
            anomalies = self._get_anomalies_summary(hours)
            top_processes = self._get_top_processes(hours)
            cost_info = self._get_cost_summary()
            
            # Build context for LLM
            context = f"""
You are a DevOps AI assistant analyzing system metrics.

**System:** {self.device_name}
**Period:** Last {hours} hour(s)

**Metrics Summary:**
{metrics_summary}

**Top Processes:**
{top_processes}

**Cost Analysis:**
{cost_info}

**Anomalies:**
{anomalies}

Provide a brief, actionable summary (3-4 sentences) of the system health and any recommendations.
"""
            
            response = self.llm.ask(
                message=context,
                system_prompt="You are an expert DevOps engineer analyzing system metrics. Be concise and actionable."
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return f"Error generating insights: {str(e)}"
    
    def answer_question(self, question: str) -> str:
        """Answer natural language questions about the system"""
        
        if not self.llm.is_available():
            return "⚠️  LLM not available. Set GROQ_API_KEY."
        
        try:
            # Get system context
            metrics = self._get_metrics_summary(hours=24)
            processes = self._get_top_processes(hours=24)
            cost = self._get_cost_summary()
            
            context = f"""
**System:** {self.device_name}

**Current Metrics:**
{metrics}

**Top Processes:**
{processes}

**Cost:**
{cost}

**User Question:** {question}

Answer the question based on the data above. Be specific and concise.
"""
            
            response = self.llm.ask(
                message=context,
                system_prompt="You are a helpful DevOps assistant. Answer questions about system metrics accurately and concisely."
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return f"Error: {str(e)}"
    
    def _get_metrics_summary(self, hours: int) -> str:
        """Get metrics summary"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT 
                    AVG(cpu_percent) as avg_cpu,
                    MAX(cpu_percent) as max_cpu,
                    AVG(memory_percent) as avg_mem,
                    MAX(memory_percent) as max_mem,
                    AVG(load_avg_1min) as avg_load
                FROM system_metrics
                WHERE timestamp > datetime('now', '-{hours} hours')
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                return "No data available"
            
            row = df.iloc[0]
            return f"""
- CPU: Avg {row['avg_cpu']:.1f}%, Max {row['max_cpu']:.1f}%
- Memory: Avg {row['avg_mem']:.1f}%, Max {row['max_mem']:.1f}%
- Load: Avg {row['avg_load']:.2f}
"""
        except:
            return "Unable to fetch metrics"
    
    def _get_top_processes(self, hours: int) -> str:
        """Get top processes"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT process_name, AVG(cpu_percent) as avg_cpu
                FROM process_data
                WHERE timestamp > datetime('now', '-{hours} hours')
                GROUP BY process_name
                ORDER BY avg_cpu DESC
                LIMIT 5
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                return "No process data"
            
            result = []
            for _, row in df.iterrows():
                result.append(f"- {row['process_name']}: {row['avg_cpu']:.1f}% CPU")
            
            return "\n".join(result)
        except:
            return "Unable to fetch processes"
    
    def _get_cost_summary(self) -> str:
        """Get cost summary"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = """
                SELECT estimated_hourly_usd, estimated_daily_usd
                FROM cost_analysis
                ORDER BY timestamp DESC
                LIMIT 1
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                return "No cost data"
            
            row = df.iloc[0]
            return f"${row['estimated_hourly_usd']:.4f}/hr, ${row['estimated_daily_usd']:.2f}/day"
        except:
            return "Unable to fetch cost"
    
    def _get_anomalies_summary(self, hours: int) -> str:
        """Get anomalies summary"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT COUNT(*) as count, severity
                FROM anomalies
                WHERE timestamp > datetime('now', '-{hours} hours')
                GROUP BY severity
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                return "No anomalies detected"
            
            result = []
            for _, row in df.iterrows():
                result.append(f"{row['count']} {row['severity']}")
            
            return ", ".join(result)
        except:
            return "No anomalies"
