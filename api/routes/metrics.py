"""
Metrics API endpoints
"""

from fastapi import APIRouter, Depends, Query
from typing import Optional
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from api.schemas import MetricsListResponse, MetricResponse
from api.auth import get_current_user
from utils.db_postgres import db

router = APIRouter(prefix="/metrics", tags=["Metrics"])

@router.get("", response_model=MetricsListResponse)
async def get_metrics(
    device_id: Optional[str] = None,
    hours: int = Query(24, ge=1, le=168),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    current_user: dict = Depends(get_current_user)
):
    """Get metrics with optional filtering"""
    
    # Build query
    where_clause = f"WHERE timestamp >= NOW() - INTERVAL '{hours} hours'"
    if device_id:
        where_clause += f" AND device_id = '{device_id}'"
    
    # Count total
    count_query = f"SELECT COUNT(*) as total FROM metrics {where_clause}"
    count_result = db.execute_query(count_query)
    total = count_result[0]['total'] if count_result else 0
    
    # Get paginated data
    offset = (page - 1) * page_size
    query = f"""
    SELECT metric_id, device_id, cpu_percent, memory_percent, disk_percent, timestamp
    FROM metrics
    {where_clause}
    ORDER BY timestamp DESC
    LIMIT {page_size} OFFSET {offset}
    """
    
    metrics = db.execute_query(query)
    
    return {
        "metrics": metrics or [],
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/latest/{device_id}", response_model=MetricResponse)
async def get_latest_metric(device_id: str, current_user: dict = Depends(get_current_user)):
    """Get latest metric for a device"""
    query = """
    SELECT metric_id, device_id, cpu_percent, memory_percent, disk_percent, timestamp
    FROM metrics
    WHERE device_id = %s
    ORDER BY timestamp DESC
    LIMIT 1
    """
    result = db.execute_query(query, (device_id,))
    
    if not result:
        raise HTTPException(status_code=404, detail="No metrics found for device")
    
    return result[0]

@router.get("/summary/{device_id}")
async def get_metrics_summary(
    device_id: str,
    hours: int = Query(24, ge=1, le=168),
    current_user: dict = Depends(get_current_user)
):
    """Get metrics summary (avg, min, max) for a device"""
    query = f"""
    SELECT 
        AVG(cpu_percent) as avg_cpu,
        MIN(cpu_percent) as min_cpu,
        MAX(cpu_percent) as max_cpu,
        AVG(memory_percent) as avg_memory,
        MIN(memory_percent) as min_memory,
        MAX(memory_percent) as max_memory,
        AVG(disk_percent) as avg_disk,
        MIN(disk_percent) as min_disk,
        MAX(disk_percent) as max_disk,
        COUNT(*) as total_records
    FROM metrics
    WHERE device_id = %s
    AND timestamp >= NOW() - INTERVAL '{hours} hours'
    """
    result = db.execute_query(query, (device_id,))
    
    if not result:
        return {"message": "No data available"}
    
    return result[0]
