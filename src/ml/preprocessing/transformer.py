"""
Label encoding and data transformation.
Converts text labels to numeric format.
"""

import logging
from typing import Dict, Tuple, Optional

import pandas as pd
import numpy as np

from src.common.exceptions import DataProcessingException
from src.common.types import PredictionLabel

logger = logging.getLogger(__name__)


class LabelEncoder:
    """Encode string labels to numeric values."""

    # Mapping: any label that is not "BENIGN" is considered an attack
    LABEL_MAPPING = {
        "BENIGN": 0,
    }

    @staticmethod
    def encode_labels(labels: pd.Series) -> Tuple[pd.Series, Dict[int, str]]:
        """Encode labels to numeric format."""
        logger.info(f"Encoding labels")

        # Unique labels
        unique_labels = labels.unique()
        logger.info(f"Unique labels: {unique_labels}")
        logger.info(f"Label value counts:\n{labels.value_counts()}")

        # Create reverse mapping
        reverse_mapping = {}
        encoded = labels.copy()

        for label in unique_labels:
            if label == "BENIGN":
                encoded = encoded.replace(label, 0)
                reverse_mapping[0] = "BENIGN"
            else:
                # All attacks mapped to 1
                encoded = encoded.replace(label, 1)
                if 1 not in reverse_mapping:
                    reverse_mapping[1] = "ATTACK"

        logger.info(f"Encoded labels. Value counts:\n{encoded.value_counts()}")
        logger.info(f"Reverse mapping: {reverse_mapping}")

        return encoded.astype(int), reverse_mapping

    @staticmethod
    def get_class_distribution(labels: pd.Series) -> Dict[int, float]:
        """Get class distribution as percentages."""
        value_counts = labels.value_counts()
        total = len(labels)
        distribution = {
            int(label): (count / total) * 100 for label, count in value_counts.items()
        }
        return distribution


class FeatureSelector:
    """Select relevant features."""

    @staticmethod
    def drop_categorical_columns(df: pd.DataFrame) -> pd.DataFrame:
        """Drop non-numeric columns."""
        initial_cols = len(df.columns)
        df = df.select_dtypes(include=[np.number])
        dropped = initial_cols - len(df.columns)
        if dropped > 0:
            logger.info(f"Dropped {dropped} non-numeric columns")
        return df

    @staticmethod
    def remove_low_variance_features(df: pd.DataFrame, threshold: float = 0.01) -> pd.DataFrame:
        """Remove features with very low variance."""
        logger.info(f"Removing low-variance features (threshold={threshold})")

        initial_cols = len(df.columns)
        variances = df.var()
        high_variance_cols = variances[variances > threshold].index.tolist()

        df = df[high_variance_cols]
        removed = initial_cols - len(df.columns)
        if removed > 0:
            logger.info(f"Removed {removed} low-variance features")

        return df

    @staticmethod
    def select_top_features(df: pd.DataFrame, n_features: Optional[int] = None) -> pd.DataFrame:
        """Select top N features by variance."""
        if n_features is None or n_features >= len(df.columns):
            return df

        logger.info(f"Selecting top {n_features} features by variance")

        variances = df.var()
        top_features = variances.nlargest(n_features).index.tolist()
        df = df[top_features]

        logger.info(f"Selected {len(top_features)} features")
        return df
