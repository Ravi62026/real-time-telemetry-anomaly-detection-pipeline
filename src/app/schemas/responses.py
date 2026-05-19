"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, Dict, Any

from pydantic import BaseModel, Field


class TelemetryEventSchema(BaseModel):
    """Telemetry event schema."""

    event_id: str
    source: str
    destination_port: Optional[int] = None
    flow_duration: Optional[float] = None
    total_fwd_packets: Optional[float] = None
    total_bwd_packets: Optional[float] = None
    total_length_fwd: Optional[float] = None
    total_length_bwd: Optional[float] = None
    flow_bytes_per_sec: Optional[float] = None
    flow_packets_per_sec: Optional[float] = None
    raw_features: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class PredictionSchema(BaseModel):
    """Prediction schema."""

    prediction_id: str
    telemetry_event_id: str
    predicted_label: int  # 0=BENIGN, 1=ATTACK
    confidence_score: float = Field(ge=0.0, le=1.0)
    is_anomaly: bool
    model_version: str
    inference_time_ms: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class PredictionRequest(BaseModel):
    """Request for single prediction."""

    features: Dict[str, float]
    metadata: Optional[Dict[str, Any]] = None


class PredictionResponse(BaseModel):
    """Response for prediction."""

    prediction_id: str
    predicted_label: int
    is_anomaly: bool
    confidence_score: float
    label_text: str  # "BENIGN" or "ATTACK"
    inference_time_ms: float


class ModelMetricsSchema(BaseModel):
    """Model metrics schema."""

    model_version: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: Optional[float] = None
    train_samples: int
    test_samples: int
    feature_count: int
    class_distribution: Optional[Dict[str, float]] = None
    training_duration_sec: Optional[float] = None
    trained_at: datetime

    class Config:
        from_attributes = True


class AlertSchema(BaseModel):
    """Alert schema."""

    alert_id: str
    prediction_id: str
    telemetry_event_id: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    attack_type: Optional[str] = None
    description: Optional[str] = None
    confidence_score: float
    acknowledged: bool = False
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    app_name: str
    app_version: str
    environment: str
    database_connected: bool
    model_loaded: bool
    streaming_active: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MetricsResponse(BaseModel):
    """Aggregated metrics response."""

    model_version: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    total_predictions: int
    anomalies_detected: int
    detection_rate: float
    last_updated: datetime


class ErrorResponse(BaseModel):
    """Standard error response."""

    error_code: str
    error_message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
