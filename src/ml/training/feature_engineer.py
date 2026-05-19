"""
Feature engineering for ML model.
"""

import logging
from typing import List, Tuple

import pandas as pd
import numpy as np
from sklearn.preprocessing import PolynomialFeatures

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Engineer features for ML model."""

    @staticmethod
    def create_interaction_features(
        X: pd.DataFrame, feature_pairs: List[Tuple[str, str]] = None
    ) -> pd.DataFrame:
        """Create interaction features between pairs of features."""
        X_new = X.copy()

        if feature_pairs is None:
            # Select top features by variance for interaction
            variances = X.var()
            top_features = variances.nlargest(5).index.tolist()
            feature_pairs = [(top_features[i], top_features[j]) 
                           for i in range(len(top_features)) 
                           for j in range(i + 1, len(top_features))]

        for feat1, feat2 in feature_pairs:
            if feat1 in X.columns and feat2 in X.columns:
                new_col = f"{feat1}_x_{feat2}"
                X_new[new_col] = X[feat1] * X[feat2]

        logger.info(f"Created {len(feature_pairs)} interaction features")
        return X_new

    @staticmethod
    def create_polynomial_features(
        X: pd.DataFrame, degree: int = 2, include_bias: bool = False
    ) -> pd.DataFrame:
        """Create polynomial features."""
        logger.info(f"Creating polynomial features (degree={degree})")

        poly = PolynomialFeatures(degree=degree, include_bias=include_bias)
        X_poly = poly.fit_transform(X)

        feature_names = poly.get_feature_names_out(X.columns)
        X_new = pd.DataFrame(X_poly, columns=feature_names)

        logger.info(f"Created {len(feature_names)} polynomial features")
        return X_new

    @staticmethod
    def create_statistical_features(X: pd.DataFrame) -> pd.DataFrame:
        """Create statistical features from existing features."""
        X_new = X.copy()

        # Row-wise statistics
        X_new["row_mean"] = X.mean(axis=1)
        X_new["row_std"] = X.std(axis=1)
        X_new["row_max"] = X.max(axis=1)
        X_new["row_min"] = X.min(axis=1)
        X_new["row_range"] = X_new["row_max"] - X_new["row_min"]

        logger.info("Created statistical features")
        return X_new

    @staticmethod
    def create_ratio_features(
        X: pd.DataFrame, numerator_cols: List[str], denominator_cols: List[str]
    ) -> pd.DataFrame:
        """Create ratio features from numerator and denominator columns."""
        X_new = X.copy()

        for num_col in numerator_cols:
            for den_col in denominator_cols:
                if num_col in X.columns and den_col in X.columns:
                    new_col = f"{num_col}_div_{den_col}"
                    # Avoid division by zero
                    X_new[new_col] = X[num_col] / (X[den_col] + 1e-10)

        logger.info("Created ratio features")
        return X_new
