"""Centralized alert data access layer"""
from utils.db_postgres import db
from datetime import datetime, timedelta
import streamlit as st

class AlertService:
    
    @staticmethod
    @st.cache_data(ttl=60)
    def get_alert_counts():
        """Get alert counts by severity - cached 60s"""
        result = db.execute_query("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN severity='critical' THEN 1 ELSE 0 END) as critical,
                SUM(CASE WHEN severity='high' THEN 1 ELSE 0 END) as high,
                SUM(CASE WHEN severity='medium' THEN 1 ELSE 0 END) as medium,
                SUM(CASE WHEN severity='low' THEN 1 ELSE 0 END) as low,
                SUM(CASE WHEN status='active' THEN 1 ELSE 0 END) as active
            FROM alerts
        """)
        return result[0] if result else {}
    
    @staticmethod
    def get_alerts(filters=None, limit=None, offset=0):
        """Get filtered alert list"""
        query = """
            SELECT 
                a.alert_id,
                a.rule_id,
                a.source,
                a.metric_type,
                a.severity,
                a.title,
                a.message,
                a.context,
                a.status,
                a.detected_at,
                a.acknowledged_at,
                a.resolved_at,
                d.device_name,
                d.device_id
            FROM alerts a
            LEFT JOIN devices d ON a.source = d.device_name
            WHERE 1=1
        """
        params = []
        
        if filters:
            if filters.get('severity') and filters['severity'] != 'All':
                query += " AND a.severity = %s"
                params.append(filters['severity'].lower())
            
            if filters.get('status') and filters['status'] != 'All':
                query += " AND a.status = %s"
                params.append(filters['status'].lower())
            
            if filters.get('device') and filters['device'] != 'All':
                query += " AND d.device_name = %s"
                params.append(filters['device'])
            
            if filters.get('search'):
                query += " AND (a.message ILIKE %s OR a.title ILIKE %s)"
                search_pattern = f"%{filters['search']}%"
                params.append(search_pattern)
                params.append(search_pattern)
            
            if filters.get('time_hours'):
                query += " AND a.detected_at >= NOW() - INTERVAL '%s hours'"
                params.append(filters['time_hours'])
        
        query += " ORDER BY a.detected_at DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        if offset:
            query += f" OFFSET {offset}"
        
        return db.execute_query(query, tuple(params) if params else None)
    
    @staticmethod
    def get_recent_alerts(limit=10):
        """Get most recent alerts"""
        return AlertService.get_alerts(limit=limit)
    
    @staticmethod
    def acknowledge_alert(alert_id, username=None):
        """Acknowledge an alert"""
        try:
            db.execute_update("""
                UPDATE alerts 
                SET status = 'acknowledged',
                    acknowledged_at = NOW()
                WHERE alert_id = %s
            """, (alert_id,))
            return True, "Alert acknowledged successfully"
        except Exception as e:
            return False, f"Failed to acknowledge alert: {str(e)}"
    
    @staticmethod
    def resolve_alert(alert_id):
        """Resolve an alert"""
        try:
            db.execute_update("""
                UPDATE alerts 
                SET status = 'resolved',
                    resolved_at = NOW()
                WHERE alert_id = %s
            """, (alert_id,))
            return True, "Alert resolved successfully"
        except Exception as e:
            return False, f"Failed to resolve alert: {str(e)}"
    
    @staticmethod
    def bulk_acknowledge(alert_ids, username=None):
        """Acknowledge multiple alerts"""
        try:
            for alert_id in alert_ids:
                AlertService.acknowledge_alert(alert_id, username)
            return True, f"Successfully acknowledged {len(alert_ids)} alerts"
        except Exception as e:
            return False, f"Failed to acknowledge alerts: {str(e)}"
    
    @staticmethod
    def bulk_resolve(alert_ids):
        """Resolve multiple alerts"""
        try:
            for alert_id in alert_ids:
                AlertService.resolve_alert(alert_id)
            return True, f"Successfully resolved {len(alert_ids)} alerts"
        except Exception as e:
            return False, f"Failed to resolve alerts: {str(e)}"
    
    @staticmethod
    def get_alert_details(alert_id):
        """Get detailed information for a specific alert"""
        result = db.execute_query("""
            SELECT 
                a.*,
                d.device_name,
                d.hostname,
                d.ip_address
            FROM alerts a
            LEFT JOIN devices d ON a.source = d.device_name
            WHERE a.alert_id = %s
        """, (alert_id,))
        return result[0] if result else None

