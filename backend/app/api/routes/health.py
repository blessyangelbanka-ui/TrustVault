
from fastapi import APIRouter

from app.core.config import settings


router = APIRouter(tags=["System"])


@router.get("/health")
async def health_check():
    """
    Basic application health endpoint.
    """

    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }
