"""
Central Server - Database Models for Multi-Device Monitoring
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
import os

Base = declarative_base()

class Device(Base):
    """Device registration table"""
    __tablename__ = 'devices'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(100), unique=True, nullable=False, index=True)
    device_name = Column(String(200), nullable=False)
    platform = Column(String(50))
    ip_address = Column(String(50))
    hostname = Column(String(200))
    status = Column(String(20), default='online')
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    registered_at = Column(DateTime, default=datetime.utcnow)
    
    cpu_count = Column(Integer)
    total_memory_gb = Column(Float)
    total_disk_gb = Column(Float)
    os_version = Column(String(100))
    
    tags = Column(JSON)
    device_meta = Column(JSON)
    
    metrics = relationship("Metric", back_populates="device", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="device", cascade="all, delete-orphan")
    performance_scores = relationship("PerformanceScore", back_populates="device", cascade="all, delete-orphan")


class Metric(Base):
    __tablename__ = 'metrics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(100), ForeignKey('devices.device_id'), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    cpu_percent = Column(Float)
    memory_percent = Column(Float)
    disk_percent = Column(Float)
    load_avg_1min = Column(Float)
    network_bytes_sent = Column(Float)
    network_bytes_recv = Column(Float)
    
    is_anomaly = Column(Boolean, default=False)
    custom_metrics = Column(JSON)
    
    device = relationship("Device", back_populates="metrics")


class Alert(Base):
    __tablename__ = 'alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(100), ForeignKey('devices.device_id'), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    alert_type = Column(String(50))
    severity = Column(String(20))
    message = Column(Text)
    value = Column(Float)
    
    acknowledged = Column(Boolean, default=False)
    resolved = Column(Boolean, default=False)
    
    device = relationship("Device", back_populates="alerts")


class PerformanceScore(Base):
    __tablename__ = 'performance_scores'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(100), ForeignKey('devices.device_id'), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    overall_score = Column(Float)
    cpu_score = Column(Float)
    memory_score = Column(Float)
    grade = Column(String(5))
    
    device = relationship("Device", back_populates="performance_scores")


def get_db_path():
    """Get absolute path for database"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.path.join(base_dir, 'database')
    os.makedirs(db_dir, exist_ok=True)
    return os.path.join(db_dir, 'devops_central.db')


def init_database():
    """Initialize database and create tables"""
    db_path = get_db_path()
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get database session"""
    engine = init_database()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


if __name__ == "__main__":
    print("🗄️  Initializing multi-device database...")
    engine = init_database()
    db_path = get_db_path()
    print("✅ Database initialized successfully!")
    print(f"📊 Tables created: {list(Base.metadata.tables.keys())}")
    print(f"💾 Database location: {db_path}")
