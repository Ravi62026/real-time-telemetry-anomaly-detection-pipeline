"""
Model evaluation and metrics computation.
"""

import logging
from typing import Dict, Any

import pandas as pd
import numpy as np
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_curve,
    auc,
    precision_recall_curve,
)

logger = logging.getLogger(__name__)


class ModelEvaluator:
    """Evaluate model performance."""

    @staticmethod
    def generate_report(y_true: pd.Series, y_pred: np.ndarray) -> Dict[str, Any]:
        """Generate comprehensive evaluation report."""
        report = classification_report(y_true, y_pred, output_dict=True)
        cm = confusion_matrix(y_true, y_pred)

        return {
            "classification_report": report,
            "confusion_matrix": cm.tolist(),
            "true_negatives": int(cm[0, 0]),
            "false_positives": int(cm[0, 1]),
            "false_negatives": int(cm[1, 0]),
            "true_positives": int(cm[1, 1]),
        }

    @staticmethod
    def compute_roc_curve(
        y_true: pd.Series, y_pred_proba: np.ndarray
    ) -> Dict[str, Any]:
        """Compute ROC curve."""
        fpr, tpr, thresholds = roc_curve(y_true, y_pred_proba)
        roc_auc = auc(fpr, tpr)

        return {
            "fpr": fpr.tolist(),
            "tpr": tpr.tolist(),
            "thresholds": thresholds.tolist(),
            "auc": float(roc_auc),
        }

    @staticmethod
    def compute_precision_recall_curve(
        y_true: pd.Series, y_pred_proba: np.ndarray
    ) -> Dict[str, Any]:
        """Compute precision-recall curve."""
        precision, recall, thresholds = precision_recall_curve(y_true, y_pred_proba)

        return {
            "precision": precision.tolist(),
            "recall": recall.tolist(),
            "thresholds": thresholds.tolist(),
        }
