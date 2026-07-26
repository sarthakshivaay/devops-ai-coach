"""Pydantic schemas for API request/response validation"""
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Union
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class LoginRequest(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    user_id: int
    username: str
    email: Optional[str]
    role: str

class DeviceResponse(BaseModel):
    device_id: Union[str, int]  # Accept both
    device_name: str
    platform: str
    is_active: bool
    created_at: datetime
    
    @field_validator('device_id', mode='before')
    @classmethod
    def convert_device_id(cls, v):
        return str(v)  # Always return as string
    
    class Config:
        from_attributes = True

class DeviceRegisterRequest(BaseModel):
    device_id: str
    device_name: str
    platform: str

class MetricResponse(BaseModel):
    metric_id: int
    device_id: Union[str, int]
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    timestamp: datetime
    
    @field_validator('device_id', mode='before')
    @classmethod
    def convert_device_id(cls, v):
        return str(v)
    
    class Config:
        from_attributes = True

class MetricsListResponse(BaseModel):
    metrics: List[MetricResponse]
    total: int
    page: int
    page_size: int

class AlertResponse(BaseModel):
    alert_id: int
    severity: str
    title: str
    message: str
    metric_type: str
    status: str
    detected_at: datetime
    acknowledged_at: Optional[datetime]
    resolved_at: Optional[datetime]

class AlertsListResponse(BaseModel):
    alerts: List[AlertResponse]
    total: int
    page: int
    page_size: int

class AlertAcknowledgeRequest(BaseModel):
    acknowledged_by: Optional[str] = None

class AlertResolveRequest(BaseModel):
    resolved_by: Optional[str] = None
    resolution_notes: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    database: str

class MessageResponse(BaseModel):
    message: str
    success: bool
