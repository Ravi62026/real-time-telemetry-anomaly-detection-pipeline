"""
Core application services for predictions and metrics.
"""

import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_

from src.app.models.database_models import (
    Prediction,
    TelemetryEvent,
    ModelMetrics,
    Alert,
)
from src.common.utils import generate_id
from src.common.exceptions import DatabaseException

logger = logging.getLogger(__name__)


class PredictionService:
    """Service for managing predictions."""

    @staticmethod
    async def store_prediction(
        session: AsyncSession,
        telemetry_event_id: str,
        predicted_label: int,
        confidence_score: float,
        model_version: str = "1.0.0",
        inference_time_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Store prediction in database."""
        try:
            is_anomaly = predicted_label == 1

            prediction = Prediction(
                prediction_id=generate_id(),
                telemetry_event_id=telemetry_event_id,
                predicted_label=predicted_label,
                confidence_score=confidence_score,
                is_anomaly=is_anomaly,
                model_version=model_version,
                inference_time_ms=inference_time_ms,
                metadata=metadata or {},
            )

            session.add(prediction)
            await session.flush()
            await session.commit()

            logger.debug(f"Stored prediction: {prediction.prediction_id}")
            return prediction.prediction_id

        except Exception as e:
            await session.rollback()
            raise DatabaseException(f"Failed to store prediction: {str(e)}")

    @staticmethod
    async def get_recent_anomalies(
        session: AsyncSession, limit: int = 100
    ) -> List[Prediction]:
        """Get recent detected anomalies."""
        try:
            stmt = (
                select(Prediction)
                .where(Prediction.is_anomaly == True)
                .order_by(desc(Prediction.timestamp))
                .limit(limit)
            )
            result = await session.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise DatabaseException(f"Failed to get anomalies: {str(e)}")

    @staticmethod
    async def get_prediction_stats(session: AsyncSession, hours: int = 24) -> Dict[str, Any]:
        """Get prediction statistics."""
        try:
            since = datetime.utcnow() - timedelta(hours=hours)

            stmt = select(Prediction).where(Prediction.timestamp >= since)
            result = await session.execute(stmt)
            predictions = result.scalars().all()

            if not predictions:
                return {
                    "total": 0,
                    "anomalies": 0,
                    "detection_rate": 0.0,
                    "avg_confidence": 0.0,
                }

            total = len(predictions)
            anomalies = sum(1 for p in predictions if p.is_anomaly)
            avg_confidence = sum(p.confidence_score for p in predictions) / total

            return {
                "total": total,
                "anomalies": anomalies,
                "detection_rate": (anomalies / total) * 100,
                "avg_confidence": avg_confidence,
            }

        except Exception as e:
            raise DatabaseException(f"Failed to get stats: {str(e)}")


class MetricsService:
    """Service for model metrics."""

    @staticmethod
    async def store_metrics(
        session: AsyncSession,
        model_version: str,
        accuracy: float,
        precision: float,
        recall: float,
        f1_score: float,
        train_samples: int,
        test_samples: int,
        feature_count: int,
        class_distribution: Optional[Dict[str, float]] = None,
        training_duration_sec: Optional[float] = None,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Store model metrics."""
        try:
            metrics = ModelMetrics(
                model_version=model_version,
                accuracy=accuracy,
                precision=precision,
                recall=recall,
                f1_score=f1_score,
                train_samples=train_samples,
                test_samples=test_samples,
                feature_count=feature_count,
                class_distribution=class_distribution or {},
                training_duration_sec=training_duration_sec,
                hyperparameters=hyperparameters or {},
                trained_at=datetime.utcnow(),
            )

            session.add(metrics)
            await session.commit()
            logger.info(f"Stored metrics for model {model_version}")

        except Exception as e:
            await session.rollback()
            raise DatabaseException(f"Failed to store metrics: {str(e)}")

    @staticmethod
    async def get_latest_metrics(session: AsyncSession) -> Optional[ModelMetrics]:
        """Get latest model metrics."""
        try:
            stmt = select(ModelMetrics).order_by(desc(ModelMetrics.created_at)).limit(1)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise DatabaseException(f"Failed to get metrics: {str(e)}")
