"""Shared alert statistics and analytics calculations"""
from utils.db_postgres import db
from datetime import datetime, timedelta
import streamlit as st

class AlertStats:
    
    @staticmethod
    @st.cache_data(ttl=300)
    def calculate_mttr():
        """Calculate Mean Time To Resolve in minutes"""
        result = db.execute_query("""
            SELECT AVG(EXTRACT(epoch FROM (resolved_at - detected_at))) / 60 as mttr_minutes
            FROM alerts 
            WHERE status = 'resolved' 
            AND resolved_at IS NOT NULL
            AND detected_at IS NOT NULL
        """)
        if result and result[0]['mttr_minutes']:
            return round(result[0]['mttr_minutes'], 2)
        return 0
    
    @staticmethod
    @st.cache_data(ttl=300)
    def get_alert_trends(days=7):
        """Get alert trends for last N days"""
        return db.execute_query("""
            SELECT 
                DATE(detected_at) as date,
                COUNT(*) as count,
                severity
            FROM alerts
            WHERE detected_at >= NOW() - INTERVAL '%s days'
            GROUP BY DATE(detected_at), severity
            ORDER BY date DESC
        """, (days,))
    
    @staticmethod
    @st.cache_data(ttl=300)
    def get_alerts_by_device(days=7):
        """Get alert counts grouped by device"""
        return db.execute_query("""
            SELECT 
                source as device_name,
                COUNT(*) as alert_count,
                SUM(CASE WHEN severity = 'critical' THEN 1 ELSE 0 END) as critical_count,
                SUM(CASE WHEN severity = 'high' THEN 1 ELSE 0 END) as high_count
            FROM alerts
            WHERE detected_at >= NOW() - INTERVAL '%s days'
            GROUP BY source
            ORDER BY alert_count DESC
        """, (days,))
    
    @staticmethod
    @st.cache_data(ttl=300)
    def get_alerts_by_hour():
        """Get alert distribution by hour of day"""
        return db.execute_query("""
            SELECT 
                EXTRACT(hour FROM detected_at) as hour,
                COUNT(*) as count
            FROM alerts
            WHERE detected_at >= NOW() - INTERVAL '7 days'
            GROUP BY EXTRACT(hour FROM detected_at)
            ORDER BY hour
        """)
    
    @staticmethod
    def get_alert_resolution_stats():
        """Get statistics on alert resolution"""
        result = db.execute_query("""
            SELECT 
                COUNT(*) as total_alerts,
                SUM(CASE WHEN status = 'resolved' THEN 1 ELSE 0 END) as resolved,
                SUM(CASE WHEN status = 'acknowledged' THEN 1 ELSE 0 END) as acknowledged,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active
            FROM alerts
        """)
        return result[0] if result else {}

