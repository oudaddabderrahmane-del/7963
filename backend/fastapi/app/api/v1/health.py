"""
Health check and system routes.
"""

from fastapi import APIRouter, status

router = APIRouter(tags=["health"])


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "7963 Platform API",
        "version": "1.0.0"
    }


@router.get("/status", status_code=status.HTTP_200_OK)
async def status_check():
    """Status check endpoint."""
    return {
        "status": "operational",
        "timestamp": "2024-01-01T00:00:00Z"
    }
