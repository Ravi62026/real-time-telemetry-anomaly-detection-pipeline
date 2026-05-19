"""
API routes for predictions.
"""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.schemas.responses import (
    PredictionRequest,
    PredictionResponse,
    ErrorResponse,
)
from src.app.database.connection import get_session
from src.app.services.prediction_service import PredictionService
from src.ml.inference.predictor import ModelPredictor
from src.common.exceptions import InferenceException, ModelException
from src.common.utils import generate_id, get_timestamp

logger = logging.getLogger(__name__)

router = APIRouter(tags=["predictions"], prefix="/api")

# Global predictor instance
_predictor: ModelPredictor = None


async def get_predictor() -> ModelPredictor:
    """Get or create predictor instance."""
    global _predictor
    if _predictor is None:
        _predictor = ModelPredictor()
        try:
            _predictor.load_all()
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise

    return _predictor


@router.post("/predict", response_model=PredictionResponse)
async def predict(
    request: PredictionRequest,
    session: AsyncSession = Depends(get_session),
    predictor: ModelPredictor = Depends(get_predictor),
) -> PredictionResponse:
    """Make prediction on telemetry data."""
    try:
        # Generate IDs
        prediction_id = generate_id()
        event_id = generate_id()

        # Make prediction
        prediction, confidence = predictor.predict_single(request.features)
        label_text = predictor.get_prediction_label(prediction)

        # Store in database
        await PredictionService.store_prediction(
            session=session,
            telemetry_event_id=event_id,
            predicted_label=prediction,
            confidence_score=confidence,
            metadata=request.metadata or {},
        )

        return PredictionResponse(
            prediction_id=prediction_id,
            predicted_label=prediction,
            is_anomaly=(prediction == 1),
            confidence_score=confidence,
            label_text=label_text,
            inference_time_ms=0.0,
        )

    except (InferenceException, ModelException) as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/recent-anomalies")
async def get_recent_anomalies(
    limit: int = 100,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Get recent detected anomalies."""
    try:
        anomalies = await PredictionService.get_recent_anomalies(session, limit)
        return {
            "count": len(anomalies),
            "anomalies": [
                {
                    "prediction_id": a.prediction_id,
                    "timestamp": a.timestamp.isoformat(),
                    "confidence_score": a.confidence_score,
                }
                for a in anomalies
            ],
        }
    except Exception as e:
        logger.error(f"Error fetching anomalies: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch anomalies")
