"""
Central config: loads .env and exposes settings.
"""

from pathlib import Path
from dotenv import load_dotenv
import os

# Project root: devops-ai-coach-mac/
ROOT = Path(__file__).resolve().parent.parent

# Load .env once
ENV_PATH = ROOT / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

# Public config values
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
APP_ENV = os.getenv("APP_ENV", "development")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
