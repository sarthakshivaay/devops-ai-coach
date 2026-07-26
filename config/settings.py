"""
DevOps AI Coach - Settings (Complete Final Version)
"""
import os
import yaml
from typing import Optional, Dict, Any
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Device configuration
    device_name: str = Field(default="unknown-device", env="DEVICE_NAME")
    platform: str = Field(default="mac", env="PLATFORM")
    
    # Database
    db_path: str = Field(default="./data/metrics_mac.db", env="DB_PATH")
    
    # Groq API (ALL fields)
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.1-8b-instant", env="GROQ_MODEL")
    groq_max_tokens: int = Field(default=1024, env="GROQ_MAX_TOKENS")
    groq_temperature: float = Field(default=0.7, env="GROQ_TEMPERATURE")
    groq_timeout: int = Field(default=30, env="GROQ_TIMEOUT")
    
    # Monitoring
    collection_interval: int = Field(default=30, env="COLLECTION_INTERVAL")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="./data/logs/agent.log", env="LOG_FILE")
    
    # Email Alerts
    smtp_server: Optional[str] = Field(default=None, env="SMTP_SERVER")
    smtp_port: Optional[int] = Field(default=587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    alert_email: Optional[str] = Field(default=None, env="ALERT_EMAIL")
    
    # Slack Alerts (Optional)
    slack_webhook_url: Optional[str] = Field(default=None, env="SLACK_WEBHOOK_URL")
    
    # Discord Alerts (Optional)
    discord_webhook_url: Optional[str] = Field(default=None, env="DISCORD_WEBHOOK_URL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "allow"
        case_sensitive = False

# Initialize settings
settings = Settings()

# Load YAML config for cost analysis
def load_config() -> Dict[str, Any]:
    """Load platform-specific configuration from YAML"""
    config_file = Path("config") / f"{settings.platform}_config.yaml"
    
    if config_file.exists():
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    else:
        # Return default config if file doesn't exist
        return {
            'cost_model': {
                'cpu_cost_per_core_hour': 0.05,
                'memory_cost_per_gb_hour': 0.01,
                'disk_cost_per_gb_month': 0.10,
                'network_cost_per_gb': 0.05
            },
            'thresholds': {
                'cpu_warning': 80,
                'cpu_critical': 95,
                'memory_warning': 80,
                'memory_critical': 95,
                'disk_warning': 85,
                'disk_critical': 95
            }
        }

# Initialize config
config = load_config()

# Print loaded settings (without sensitive data)
if __name__ != "__main__":
    print(f"✓ Settings loaded: Platform={settings.platform}, Device={settings.device_name}")
