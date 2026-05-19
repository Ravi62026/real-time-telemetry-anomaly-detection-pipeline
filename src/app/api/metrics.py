"""
API routes for metrics and statistics.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.schemas.responses import MetricsResponse
from src.app.database.connection import get_session
from src.app.services.prediction_service import PredictionService
from src.app.services.metrics_service import MetricsService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["metrics"], prefix="/api")


@router.get("/metrics")
async def get_metrics(
    hours: int = 24,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Get model performance and prediction metrics."""
    try:
        # Get model metrics
        model_metrics = await MetricsService.get_latest_metrics(session)
        
        # Get prediction stats
        pred_stats = await PredictionService.get_prediction_stats(session, hours)

        if not model_metrics:
            raise HTTPException(status_code=404, detail="Model metrics not found")

        return {
            "model": {
                "version": model_metrics.model_version,
                "accuracy": model_metrics.accuracy,
                "precision": model_metrics.precision,
                "recall": model_metrics.recall,
                "f1_score": model_metrics.f1_score,
                "roc_auc": model_metrics.roc_auc,
            },
            "predictions": {
                "total": pred_stats["total"],
                "anomalies": pred_stats["anomalies"],
                "detection_rate": pred_stats["detection_rate"],
                "avg_confidence": pred_stats["avg_confidence"],
                "time_window_hours": hours,
            },
        }

    except Exception as e:
        logger.error(f"Error fetching metrics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch metrics")


@router.get("/traffic-stats")
async def get_traffic_stats(
    hours: int = 24,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Get aggregated traffic statistics."""
    try:
        stats = await PredictionService.get_prediction_stats(session, hours)
        return {
            "total_predictions": stats["total"],
            "total_anomalies": stats["anomalies"],
            "detection_rate_percent": stats["detection_rate"],
            "average_confidence": stats["avg_confidence"],
            "time_window_hours": hours,
        }
    except Exception as e:
        logger.error(f"Error fetching traffic stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch traffic stats")
