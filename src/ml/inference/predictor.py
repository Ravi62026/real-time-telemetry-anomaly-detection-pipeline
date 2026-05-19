"""
Real-time inference service.
Performs predictions on streaming data.
"""

import logging
from pathlib import Path
from typing import Tuple

import pandas as pd
import joblib
import numpy as np

from src.common.exceptions import ModelException, InferenceException
from src.config.settings import settings

logger = logging.getLogger(__name__)


class ModelPredictor:
    """Load and use trained model for inference."""

    def __init__(self):
        """Initialize predictor."""
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.label_mapping = {}

    def load_model(self, model_path: Path = settings.MODEL_PATH) -> None:
        """Load trained model."""
        logger.info(f"Loading model from {model_path}")
        if not model_path.exists():
            raise ModelException(f"Model not found: {model_path}")

        try:
            self.model = joblib.load(model_path)
            logger.info("Model loaded successfully")
        except Exception as e:
            raise ModelException(f"Failed to load model: {str(e)}")

    def load_scaler(self, scaler_path: Path = settings.SCALER_PATH) -> None:
        """Load feature scaler."""
        logger.info(f"Loading scaler from {scaler_path}")
        if not scaler_path.exists():
            raise ModelException(f"Scaler not found: {scaler_path}")

        try:
            self.scaler = joblib.load(scaler_path)
            logger.info("Scaler loaded successfully")
        except Exception as e:
            raise ModelException(f"Failed to load scaler: {str(e)}")

    def load_feature_mapping(self, mapping_path: Path = settings.FEATURE_NAMES_PATH) -> None:
        """Load feature column mapping."""
        logger.info(f"Loading feature mapping from {mapping_path}")
        if not mapping_path.exists():
            raise ModelException(f"Feature mapping not found: {mapping_path}")

        try:
            mapping = joblib.load(mapping_path)
            self.feature_columns = mapping.get("columns", [])
            self.label_mapping = mapping.get("label_mapping", {})
            logger.info(f"Loaded {len(self.feature_columns)} feature columns")
        except Exception as e:
            raise ModelException(f"Failed to load feature mapping: {str(e)}")

    def load_all(self) -> None:
        """Load model, scaler, and feature mapping."""
        self.load_model()
        self.load_scaler()
        self.load_feature_mapping()

    def preprocess(self, X: pd.DataFrame) -> pd.DataFrame:
        """Preprocess features for inference."""
        if self.scaler is None:
            raise InferenceException("Scaler not loaded")

        if self.feature_columns is None:
            raise InferenceException("Feature columns not loaded")

        # Ensure feature columns exist
        missing_cols = set(self.feature_columns) - set(X.columns)
        if missing_cols:
            raise InferenceException(f"Missing features: {missing_cols}")

        # Select required features
        X = X[self.feature_columns].copy()

        # Scale features
        X = self.scaler.transform(X)

        return X

    def predict(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Make predictions on preprocessed features.

        Args:
            X: Feature dataframe

        Returns:
            Tuple of (predictions, probabilities)
        """
        if self.model is None:
            raise ModelException("Model not loaded")

        try:
            X_processed = self.preprocess(X)
            predictions = self.model.predict(X_processed)
            probabilities = self.model.predict_proba(X_processed)[:, 1]
            return predictions, probabilities
        except Exception as e:
            raise InferenceException(f"Prediction failed: {str(e)}")

    def predict_single(self, features_dict: dict) -> Tuple[int, float]:
        """Predict on single sample from feature dictionary.

        Args:
            features_dict: Dictionary of feature values

        Returns:
            Tuple of (prediction, probability)
        """
        try:
            X = pd.DataFrame([features_dict])
            pred, prob = self.predict(X)
            return int(pred[0]), float(prob[0])
        except Exception as e:
            raise InferenceException(f"Single prediction failed: {str(e)}")

    def get_prediction_label(self, prediction: int) -> str:
        """Convert numeric prediction to label."""
        return self.label_mapping.get(prediction, "UNKNOWN")

    def get_model_info(self) -> dict:
        """Get model information."""
        return {
            "model_loaded": self.model is not None,
            "scaler_loaded": self.scaler is not None,
            "feature_count": len(self.feature_columns) if self.feature_columns else 0,
            "feature_columns": self.feature_columns,
            "label_mapping": self.label_mapping,
        }
