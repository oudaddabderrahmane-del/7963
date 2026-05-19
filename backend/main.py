"""
7963 Backend — Unified FastAPI Application
Re-exports the main app from /app/main.py
"""
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("7963.backend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
