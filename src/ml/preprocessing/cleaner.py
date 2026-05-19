"""
Data cleaning and normalization.
Handles missing values, infinite values, and feature scaling.
"""

import logging
from typing import Tuple, List, Optional

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

from src.common.exceptions import DataProcessingException

logger = logging.getLogger(__name__)


class DataCleaner:
    """Clean and preprocess raw data."""

    @staticmethod
    def remove_missing_values(df: pd.DataFrame, strategy: str = "drop") -> pd.DataFrame:
        """Remove or impute missing values."""
        logger.info(f"Handling missing values (strategy={strategy})")

        initial_rows = len(df)
        missing_count = df.isnull().sum().sum()
        logger.info(f"Found {missing_count} missing values")

        if missing_count == 0:
            logger.info("No missing values found")
            return df

        if strategy == "drop":
            df = df.dropna()
            logger.info(f"Dropped rows with missing values: {initial_rows - len(df)} rows removed")
        elif strategy == "mean":
            imputer = SimpleImputer(strategy="mean")
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = imputer.fit_transform(df[numeric_cols])
            logger.info("Imputed missing values with mean")
        else:
            raise DataProcessingException(f"Unknown imputation strategy: {strategy}")

        return df

    @staticmethod
    def remove_infinite_values(df: pd.DataFrame) -> pd.DataFrame:
        """Replace infinite values with NaN then remove rows."""
        logger.info("Removing infinite values")

        initial_rows = len(df)

        # Replace infinite values
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            inf_count = np.isinf(df[col]).sum()
            if inf_count > 0:
                logger.debug(f"Found {inf_count} infinite values in {col}")
                df[col] = df[col].replace([np.inf, -np.inf], np.nan)

        # Remove rows with NaN
        df = df.dropna()
        removed = initial_rows - len(df)
        if removed > 0:
            logger.info(f"Removed {removed} rows with infinite values")

        return df

    @staticmethod
    def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows."""
        initial_rows = len(df)
        df = df.drop_duplicates()
        removed = initial_rows - len(df)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate rows")
        return df

    @staticmethod
    def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
        """Normalize column names."""
        # Strip whitespace
        df.columns = df.columns.str.strip()
        # Convert to lowercase
        df.columns = df.columns.str.lower()
        # Replace spaces with underscores
        df.columns = df.columns.str.replace(" ", "_")
        logger.debug(f"Normalized column names: {df.columns.tolist()}")
        return df

    @staticmethod
    def remove_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
        """Remove rows with invalid data."""
        initial_rows = len(df)

        # Remove rows where all numeric columns are the same
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) > 0:
            df = df[numeric_df.std(axis=1) > 0]

        removed = initial_rows - len(df)
        if removed > 0:
            logger.info(f"Removed {removed} rows with invalid data")

        return df


class FeatureNormalizer:
    """Normalize/scale features."""

    def __init__(self):
        """Initialize normalizer."""
        self.scaler: Optional[StandardScaler] = None
        self.feature_columns: List[str] = []

    def fit(self, X: pd.DataFrame) -> "FeatureNormalizer":
        """Fit scaler on training data."""
        logger.info(f"Fitting StandardScaler on {len(X)} samples, {len(X.columns)} features")

        numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
        self.feature_columns = numeric_cols

        self.scaler = StandardScaler()
        self.scaler.fit(X[numeric_cols])

        logger.info(f"StandardScaler fitted on {len(numeric_cols)} numeric features")
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Transform data using fitted scaler."""
        if self.scaler is None:
            raise DataProcessingException("Scaler not fitted. Call fit() first.")

        X_scaled = X.copy()
        X_scaled[self.feature_columns] = self.scaler.transform(X[self.feature_columns])
        return X_scaled

    def fit_transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Fit and transform in one step."""
        return self.fit(X).transform(X)

    def get_feature_columns(self) -> List[str]:
        """Get list of feature columns used during fitting."""
        return self.feature_columns
