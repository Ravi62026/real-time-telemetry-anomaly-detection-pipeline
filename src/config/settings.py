"""
Application configuration management.
Loads from environment variables with sensible defaults.
"""

import os
from typing import Optional
from pathlib import Path


class Settings:
    """Application settings loaded from environment."""

    # App
    APP_NAME: str = "Telemetry Anomaly Detection Pipeline"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_RAW_DIR: Path = BASE_DIR / "data" / "raw"
    DATA_PROCESSED_DIR: Path = BASE_DIR / "data" / "processed"
    MODELS_DIR: Path = BASE_DIR / "models"
    LOGS_DIR: Path = BASE_DIR / "logs"

    # Ensure directories exist
    for dir_path in [DATA_RAW_DIR, DATA_PROCESSED_DIR, MODELS_DIR, LOGS_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://anomaly:anomaly@localhost:5432/telemetry_anomaly"
    )
    DATABASE_ECHO: bool = DEBUG
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "20"))
    DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", "40"))

    # API
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_WORKERS: int = int(os.getenv("API_WORKERS", "4"))
    API_RELOAD: bool = DEBUG

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "json"  # "json" or "standard"
    LOG_FILE: Path = LOGS_DIR / "app.log"
    LOG_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT: int = 5

    # ML Pipeline
    MODEL_PATH: Path = MODELS_DIR / "model.pkl"
    SCALER_PATH: Path = MODELS_DIR / "scaler.pkl"
    FEATURE_NAMES_PATH: Path = MODELS_DIR / "feature_names.pkl"
    PROCESSED_DATA_PATH: Path = DATA_PROCESSED_DIR / "processed_data.parquet"

    # Training
    TRAIN_TEST_SPLIT: float = 0.8
    RANDOM_STATE: int = 42
    N_ESTIMATORS: int = 100
    MAX_DEPTH: Optional[int] = 20
    MIN_SAMPLES_SPLIT: int = 5
    MIN_SAMPLES_LEAF: int = 2

    # Streaming
    STREAMING_BATCH_SIZE: int = 10
    STREAMING_DELAY_MS: float = 100  # Milliseconds between batches
    STREAMING_ENABLE: bool = os.getenv("STREAMING_ENABLE", "true").lower() == "true"

    # Inference
    INFERENCE_BATCH_SIZE: int = 32
    INFERENCE_TIMEOUT_SEC: int = 30
    CONFIDENCE_THRESHOLD: float = 0.7

    # Cache
    ENABLE_CACHE: bool = os.getenv("ENABLE_CACHE", "false").lower() == "true"
    CACHE_TTL_SEC: int = 3600

    # Feature names (will be populated during preprocessing)
    FEATURE_COLUMNS: list = []

    @classmethod
    def get_model_path(cls) -> Path:
        """Get the trained model path."""
        return cls.MODEL_PATH

    @classmethod
    def get_scaler_path(cls) -> Path:
        """Get the scaler path."""
        return cls.SCALER_PATH

    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production."""
        return cls.ENVIRONMENT == "production"

    @classmethod
    def is_development(cls) -> bool:
        """Check if running in development."""
        return cls.ENVIRONMENT == "development"


# Global settings instance
settings = Settings()
