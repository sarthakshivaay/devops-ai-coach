"""Device management API endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from api.schemas import DeviceResponse, DeviceRegisterRequest, MessageResponse
from api.auth import get_current_user
from utils.db_postgres import db

router = APIRouter(prefix="/devices", tags=["Devices"])

@router.get("", response_model=List[DeviceResponse])
async def list_devices(current_user: dict = Depends(get_current_user)):
    """Get all registered devices"""
    query = """
    SELECT device_id, device_name, platform, is_active, created_at
    FROM devices
    ORDER BY created_at DESC
    """
    devices = db.execute_query(query)
    return devices or []

@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: str, current_user: dict = Depends(get_current_user)):
    """Get specific device by ID"""
    query = """
    SELECT device_id, device_name, platform, is_active, created_at
    FROM devices
    WHERE device_id = %s
    """
    result = db.execute_query(query, (device_id,))
    
    if not result:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return result[0]

@router.post("/register", response_model=MessageResponse)
async def register_device(device: DeviceRegisterRequest, current_user: dict = Depends(get_current_user)):
    """Register a new device"""
    query = """
    INSERT INTO devices (device_id, device_name, platform, is_active, created_at)
    VALUES (%s, %s, %s, TRUE, NOW())
    ON CONFLICT (device_id) 
    DO UPDATE SET 
        device_name = EXCLUDED.device_name, 
        platform = EXCLUDED.platform, 
        is_active = TRUE
    """
    
    try:
        db.execute_update(query, (device.device_id, device.device_name, device.platform))
        return {"message": f"Device {device.device_name} registered successfully", "success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to register device: {str(e)}")

@router.delete("/{device_id}", response_model=MessageResponse)
async def deactivate_device(device_id: str, current_user: dict = Depends(get_current_user)):
    """Deactivate a device"""
    query = "UPDATE devices SET is_active = FALSE WHERE device_id = %s"
    
    try:
        db.execute_update(query, (device_id,))
        return {"message": f"Device {device_id} deactivated", "success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to deactivate device: {str(e)}")
