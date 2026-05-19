"""
API routes for health and status endpoints.
"""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.schemas.responses import HealthResponse
from src.app.database.connection import get_session
from src.config.settings import settings
from src.common.utils import get_timestamp

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(session: AsyncSession = Depends(get_session)) -> HealthResponse:
    """Health check endpoint."""
    
    # Check database connection
    try:
        await session.execute("SELECT 1")
        db_connected = True
    except Exception:
        db_connected = False

    # Check if model is loaded
    model_loaded = settings.MODEL_PATH.exists()

    return HealthResponse(
        status="healthy" if (db_connected and model_loaded) else "degraded",
        app_name=settings.APP_NAME,
        app_version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        database_connected=db_connected,
        model_loaded=model_loaded,
        streaming_active=False,
        timestamp=get_timestamp(),
    )
