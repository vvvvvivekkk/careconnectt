"""
HealthSync Configuration
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Database
DATABASE_URL = f"sqlite:///{BASE_DIR / 'healthsync.db'}"

# JWT Settings
SECRET_KEY = os.getenv("SECRET_KEY", "healthsync-super-secret-key-change-in-production-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# Encryption key for sensitive data
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "cF5hR3kL9mN2pQ8sT1vW4xY7zA0bD6eG=")

# Upload directories
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
REPORT_UPLOAD_DIR = UPLOAD_DIR / "reports"
REPORT_UPLOAD_DIR.mkdir(exist_ok=True)
IMAGE_UPLOAD_DIR = UPLOAD_DIR / "images"
IMAGE_UPLOAD_DIR.mkdir(exist_ok=True)

# Environment API (simulated)
WEATHER_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
USE_SIMULATED_ENV = not bool(WEATHER_API_KEY)

# App Settings
APP_NAME = "HealthSync"
APP_VERSION = "1.0.0"
CORS_ORIGINS = ["*"]
