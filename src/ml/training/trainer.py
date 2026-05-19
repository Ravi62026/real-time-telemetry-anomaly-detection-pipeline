"""
Machine learning model training and evaluation.
Uses RandomForest and IsolationForest for anomaly detection.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Tuple, Dict, Any

import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)

from src.common.exceptions import ModelException
from src.config.settings import settings

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Train ML model for anomaly detection."""

    def __init__(self, random_state: int = settings.RANDOM_STATE):
        """Initialize trainer."""
        self.random_state = random_state
        self.model = None
        self.isolation_forest = None
        self.feature_columns = None

    def train(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        test_size: float = 1 - settings.TRAIN_TEST_SPLIT,
    ) -> Tuple[Dict[str, Any], pd.DataFrame, pd.DataFrame]:
        """Train RandomForest model.

        Args:
            X: Feature dataframe
            y: Target series
            test_size: Test split ratio

        Returns:
            Tuple of (metrics_dict, X_train, X_test)
        """
        logger.info(f"Starting model training with {len(X)} samples")
        logger.info(f"Feature count: {len(X.columns)}")
        logger.info(f"Target distribution:\n{y.value_counts()}")

        # Store feature columns
        self.feature_columns = X.columns.tolist()

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state, stratify=y
        )

        logger.info(f"Training set size: {len(X_train)}")
        logger.info(f"Test set size: {len(X_test)}")
        logger.info(f"Train target distribution:\n{y_train.value_counts()}")
        logger.info(f"Test target distribution:\n{y_test.value_counts()}")

        # Train RandomForest
        logger.info("Training RandomForest model...")
        start_time = datetime.utcnow()

        self.model = RandomForestClassifier(
            n_estimators=settings.N_ESTIMATORS,
            max_depth=settings.MAX_DEPTH,
            min_samples_split=settings.MIN_SAMPLES_SPLIT,
            min_samples_leaf=settings.MIN_SAMPLES_LEAF,
            random_state=self.random_state,
            n_jobs=-1,
            verbose=1,
        )

        self.model.fit(X_train, y_train)

        training_duration = (datetime.utcnow() - start_time).total_seconds()
        logger.info(f"RandomForest training completed in {training_duration:.2f}s")

        # Evaluate on test set
        logger.info("Evaluating model on test set...")
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]

        metrics = self._calculate_metrics(y_test, y_pred, y_pred_proba)
        metrics["training_duration_sec"] = training_duration
        metrics["feature_count"] = len(self.feature_columns)
        metrics["train_samples"] = len(X_train)
        metrics["test_samples"] = len(X_test)

        logger.info(f"Model evaluation complete:")
        logger.info(f"  Accuracy:  {metrics['accuracy']:.4f}")
        logger.info(f"  Precision: {metrics['precision']:.4f}")
        logger.info(f"  Recall:    {metrics['recall']:.4f}")
        logger.info(f"  F1 Score:  {metrics['f1_score']:.4f}")
        logger.info(f"  ROC AUC:   {metrics.get('roc_auc', 'N/A')}")

        return metrics, X_train, X_test

    def _calculate_metrics(
        self, y_true: pd.Series, y_pred: np.ndarray, y_pred_proba: np.ndarray
    ) -> Dict[str, Any]:
        """Calculate comprehensive metrics."""
        metrics = {
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(precision_score(y_true, y_pred, zero_division=0)),
            "recall": float(recall_score(y_true, y_pred, zero_division=0)),
            "f1_score": float(f1_score(y_true, y_pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_true, y_pred_proba)),
            "class_distribution": {
                int(label): float(count / len(y_true))
                for label, count in y_true.value_counts().items()
            },
        }

        # Confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        metrics["confusion_matrix"] = cm.tolist()

        # Classification report
        report = classification_report(y_true, y_pred, output_dict=True)
        metrics["classification_report"] = report

        return metrics

    def get_feature_importance(self, top_n: int = 20) -> Dict[str, float]:
        """Get feature importance from trained model."""
        if self.model is None:
            raise ModelException("Model not trained yet")

        importances = self.model.feature_importances_
        indices = np.argsort(importances)[::-1][:top_n]

        importance_dict = {
            self.feature_columns[i]: float(importances[i]) for i in indices
        }

        logger.info(f"Top {top_n} important features:")
        for feat, imp in importance_dict.items():
            logger.info(f"  {feat}: {imp:.6f}")

        return importance_dict

    def save_model(self, model_path: Path = settings.MODEL_PATH) -> None:
        """Save trained model to disk."""
        if self.model is None:
            raise ModelException("Model not trained yet")

        logger.info(f"Saving model to {model_path}")
        joblib.dump(self.model, model_path)
        logger.info("Model saved successfully")

    def load_model(self, model_path: Path = settings.MODEL_PATH) -> None:
        """Load trained model from disk."""
        logger.info(f"Loading model from {model_path}")
        if not model_path.exists():
            raise ModelException(f"Model file not found: {model_path}")

        self.model = joblib.load(model_path)
        logger.info("Model loaded successfully")

    def predict(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Make predictions."""
        if self.model is None:
            raise ModelException("Model not trained/loaded")

        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)[:, 1]

        return predictions, probabilities
