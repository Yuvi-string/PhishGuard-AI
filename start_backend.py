"""
Startup script for PhishGuardAI backend
"""

import subprocess
import sys
import os
from pathlib import Path

def install_dependencies():
    """Install required dependencies"""
    print("Installing backend dependencies...")
    req_file = Path("backend_requirements.txt")
    if req_file.exists():
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req_file)])
    else:
        print(f"Requirements file {req_file} not found!")

def start_backend():
    """Start the backend server"""
    print("Starting PhishGuardAI backend...")
    
    # Set environment variables
    os.environ.setdefault("SECRET_KEY", "your-super-secret-key-change-in-production")
    os.environ.setdefault("DB_HOST", "localhost")
    os.environ.setdefault("DB_NAME", "phishing_detection")
    os.environ.setdefault("DB_USER", "postgres")
    os.environ.setdefault("DB_PASSWORD", "postgres")
    os.environ.setdefault("DB_PORT", "5432")
    os.environ.setdefault("REDIS_HOST", "localhost")
    os.environ.setdefault("REDIS_PORT", "6379")
    
    # Start the server with SQLite backend
    subprocess.run([
        sys.executable, "-m", "uvicorn", 
        "backend_sqlite:app", 
        "--host", "0.0.0.0", 
        "--port", "8000",
        "--reload"  # Remove in production
    ])

if __name__ == "__main__":
    print("PhishGuardAI Backend Startup")
    print("="*40)
    
    # Install dependencies first
    install_dependencies()
    
    # Start backend
    start_backend()