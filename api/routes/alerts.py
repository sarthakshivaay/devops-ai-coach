"""
Alerts API endpoints
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Optional
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from api.schemas import AlertsListResponse, AlertResponse, AlertAcknowledgeRequest, AlertResolveRequest, MessageResponse
from api.auth import get_current_user
from utils.db_postgres import db

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("", response_model=AlertsListResponse)
async def get_alerts(
    severity: Optional[str] = None,
    status: Optional[str] = None,
    hours: int = Query(24, ge=1, le=720),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    current_user: dict = Depends(get_current_user)
):
    """Get alerts with optional filtering"""
    
    # Build where clause
    where_clauses = [f"detected_at >= NOW() - INTERVAL '{hours} hours'"]
    
    if severity:
        where_clauses.append(f"severity = '{severity}'")
    if status:
        where_clauses.append(f"status = '{status}'")
    
    where_clause = "WHERE " + " AND ".join(where_clauses)
    
    # Count total
    count_query = f"SELECT COUNT(*) as total FROM alerts {where_clause}"
    count_result = db.execute_query(count_query)
    total = count_result[0]['total'] if count_result else 0
    
    # Get paginated data
    offset = (page - 1) * page_size
    query = f"""
    SELECT 
        alert_id, severity, title, message, metric_type, 
        status, detected_at, acknowledged_at, resolved_at
    FROM alerts
    {where_clause}
    ORDER BY detected_at DESC
    LIMIT {page_size} OFFSET {offset}
    """
    
    alerts = db.execute_query(query)
    
    return {
        "alerts": alerts or [],
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int, current_user: dict = Depends(get_current_user)):
    """Get specific alert by ID"""
    query = """
    SELECT 
        alert_id, severity, title, message, metric_type, 
        status, detected_at, acknowledged_at, resolved_at
    FROM alerts
    WHERE alert_id = %s
    """
    result = db.execute_query(query, (alert_id,))
    
    if not result:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return result[0]

@router.post("/{alert_id}/acknowledge", response_model=MessageResponse)
async def acknowledge_alert(
    alert_id: int,
    request: AlertAcknowledgeRequest,
    current_user: dict = Depends(get_current_user)
):
    """Acknowledge an alert"""
    acknowledged_by = request.acknowledged_by or current_user['username']
    
    query = """
    UPDATE alerts 
    SET acknowledged_at = NOW(), 
        status = 'acknowledged'
    WHERE alert_id = %s AND status = 'active'
    """
    
    try:
        result = db.execute_update(query, (alert_id,))
        if result == 0:
            raise HTTPException(status_code=404, detail="Alert not found or already acknowledged")
        
        return {
            "message": f"Alert {alert_id} acknowledged by {acknowledged_by}",
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to acknowledge alert: {str(e)}")

@router.post("/{alert_id}/resolve", response_model=MessageResponse)
async def resolve_alert(
    alert_id: int,
    request: AlertResolveRequest,
    current_user: dict = Depends(get_current_user)
):
    """Resolve an alert"""
    resolved_by = request.resolved_by or current_user['username']
    
    query = """
    UPDATE alerts 
    SET resolved_at = NOW(), 
        status = 'resolved'
    WHERE alert_id = %s AND status != 'resolved'
    """
    
    try:
        result = db.execute_update(query, (alert_id,))
        if result == 0:
            raise HTTPException(status_code=404, detail="Alert not found or already resolved")
        
        return {
            "message": f"Alert {alert_id} resolved by {resolved_by}",
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to resolve alert: {str(e)}")

@router.get("/stats/summary")
async def get_alerts_summary(
    hours: int = Query(24, ge=1, le=720),
    current_user: dict = Depends(get_current_user)
):
    """Get alerts statistics summary"""
    query = f"""
    SELECT 
        COUNT(*) as total_alerts,
        COUNT(*) FILTER (WHERE severity = 'critical') as critical,
        COUNT(*) FILTER (WHERE severity = 'high') as high,
        COUNT(*) FILTER (WHERE severity = 'warning') as warning,
        COUNT(*) FILTER (WHERE severity = 'info') as info,
        COUNT(*) FILTER (WHERE status = 'active') as active,
        COUNT(*) FILTER (WHERE status = 'acknowledged') as acknowledged,
        COUNT(*) FILTER (WHERE status = 'resolved') as resolved,
        AVG(EXTRACT(EPOCH FROM (resolved_at - detected_at))) as avg_resolution_time_seconds
    FROM alerts
    WHERE detected_at >= NOW() - INTERVAL '{hours} hours'
    """
    result = db.execute_query(query)
    
    if not result:
        return {"message": "No alerts in the specified time range"}
    
    summary = result[0]
    
    # Calculate MTTR in minutes
    if summary['avg_resolution_time_seconds']:
        summary['mttr_minutes'] = round(summary['avg_resolution_time_seconds'] / 60, 2)
    else:
        summary['mttr_minutes'] = None
    
    return summary
