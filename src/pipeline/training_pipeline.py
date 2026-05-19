"""
ML training pipeline orchestrator.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

import pandas as pd
import joblib

from src.pipeline.data_pipeline import DataPipeline
from src.ml.training.trainer import ModelTrainer
from src.config.settings import settings

logger = logging.getLogger(__name__)


class TrainingPipeline:
    """Orchestrate complete ML training pipeline."""

    def __init__(self):
        """Initialize pipeline."""
        self.data_pipeline = DataPipeline()
        self.model_trainer = ModelTrainer()
        self.metrics = None

    def run(self, data_dir: Path = settings.DATA_RAW_DIR) -> Dict[str, Any]:
        """Run complete training pipeline.

        Args:
            data_dir: Directory containing CSV files

        Returns:
            Dictionary with metrics and model info
        """
        logger.info("\n" + "=" * 80)
        logger.info("STARTING ML TRAINING PIPELINE")
        logger.info("=" * 80 + "\n")

        # 1. Data preprocessing
        logger.info("[PHASE 1] Data Preprocessing")
        logger.info("-" * 40)
        X, y, scaler = self.data_pipeline.run(data_dir)

        # 2. Model training
        logger.info("\n[PHASE 2] Model Training")
        logger.info("-" * 40)
        self.metrics, X_train, X_test = self.model_trainer.train(X, y)

        # 3. Feature importance
        logger.info("\n[PHASE 3] Feature Analysis")
        logger.info("-" * 40)
        feature_importance = self.model_trainer.get_feature_importance(top_n=20)

        # 4. Save artifacts
        logger.info("\n[PHASE 4] Saving Artifacts")
        logger.info("-" * 40)
        self.model_trainer.save_model(settings.MODEL_PATH)
        self.data_pipeline.save_scaler(settings.SCALER_PATH)
        self.data_pipeline.save_feature_mapping(settings.FEATURE_NAMES_PATH)

        # 5. Model version
        model_version = datetime.utcnow().strftime("%Y%m%d_%H%M%S")

        result = {
            "model_version": model_version,
            "status": "SUCCESS",
            "metrics": self.metrics,
            "feature_importance": feature_importance,
            "model_path": str(settings.MODEL_PATH),
            "scaler_path": str(settings.SCALER_PATH),
            "feature_names_path": str(settings.FEATURE_NAMES_PATH),
        }

        logger.info("\n" + "=" * 80)
        logger.info("ML TRAINING PIPELINE COMPLETE")
        logger.info(f"Model Version: {model_version}")
        logger.info("=" * 80 + "\n")

        return result
