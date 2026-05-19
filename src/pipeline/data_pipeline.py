"""
End-to-end data processing pipeline.
Orchestrates loading, cleaning, and preprocessing data.
"""

import logging
from pathlib import Path
from typing import Tuple

import pandas as pd
import joblib

from src.ml.preprocessing.loader import DataLoader
from src.ml.preprocessing.cleaner import DataCleaner, FeatureNormalizer
from src.ml.preprocessing.transformer import LabelEncoder, FeatureSelector
from src.config.settings import settings
from src.common.exceptions import DataProcessingException

logger = logging.getLogger(__name__)


class DataPipeline:
    """Orchestrate data loading and preprocessing."""

    def __init__(self):
        """Initialize pipeline."""
        self.scaler = FeatureNormalizer()
        self.reverse_label_mapping = {}

    def run(
        self, data_dir: Path = settings.DATA_RAW_DIR
    ) -> Tuple[pd.DataFrame, pd.Series, FeatureNormalizer]:
        """Run complete preprocessing pipeline.

        Args:
            data_dir: Directory containing CSV files

        Returns:
            Tuple of (features, labels, scaler)
        """
        logger.info("=" * 80)
        logger.info("STARTING DATA PREPROCESSING PIPELINE")
        logger.info("=" * 80)

        # 1. Load data
        logger.info("\n[STEP 1] Loading CSV files...")
        df = DataLoader.load_all_csv_files(data_dir)
        logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")

        # 2. Normalize column names
        logger.info("\n[STEP 2] Normalizing column names...")
        df = DataCleaner.normalize_column_names(df)

        # 3. Extract labels
        logger.info("\n[STEP 3] Extracting labels...")
        X, y = DataLoader.extract_label_column(df)
        logger.info(f"Features: {len(X.columns)} columns, Labels: {len(y)} samples")

        # 4. Remove missing values
        logger.info("\n[STEP 4] Removing missing values...")
        X = DataCleaner.remove_missing_values(X, strategy="drop")
        y = y[X.index]  # Align labels with features
        logger.info(f"After removing missing: {len(X)} rows")

        # 5. Remove infinite values
        logger.info("\n[STEP 5] Removing infinite values...")
        X = DataCleaner.remove_infinite_values(X)
        y = y[X.index]  # Align labels
        logger.info(f"After removing infinite: {len(X)} rows")

        # 6. Remove duplicates
        logger.info("\n[STEP 6] Removing duplicates...")
        X = DataCleaner.remove_duplicates(X)
        y = y[X.index]  # Align labels
        logger.info(f"After removing duplicates: {len(X)} rows")

        # 7. Select numeric features
        logger.info("\n[STEP 7] Selecting numeric features...")
        X = FeatureSelector.drop_categorical_columns(X)
        logger.info(f"Numeric features: {len(X.columns)}")

        # 8. Remove low-variance features
        logger.info("\n[STEP 8] Removing low-variance features...")
        X = FeatureSelector.remove_low_variance_features(X, threshold=0.01)
        logger.info(f"After removing low-variance: {len(X.columns)} features")

        # 9. Remove invalid rows
        logger.info("\n[STEP 9] Removing invalid rows...")
        X = DataCleaner.remove_invalid_rows(X)
        y = y[X.index]  # Align labels
        logger.info(f"After removing invalid rows: {len(X)} rows")

        # 10. Encode labels
        logger.info("\n[STEP 10] Encoding labels...")
        y_encoded, self.reverse_label_mapping = LabelEncoder.encode_labels(y)
        class_dist = LabelEncoder.get_class_distribution(y_encoded)
        logger.info(f"Class distribution: {class_dist}")

        # 11. Normalize features
        logger.info("\n[STEP 11] Normalizing features...")
        X = self.scaler.fit_transform(X)
        logger.info(f"Features normalized using StandardScaler")

        logger.info("\n" + "=" * 80)
        logger.info("DATA PREPROCESSING PIPELINE COMPLETE")
        logger.info(f"Final dataset: {len(X)} rows, {len(X.columns)} features")
        logger.info("=" * 80 + "\n")

        return X, y_encoded, self.scaler

    def save_scaler(self, scaler_path: Path = settings.SCALER_PATH) -> None:
        """Save fitted scaler."""
        logger.info(f"Saving scaler to {scaler_path}")
        joblib.dump(self.scaler, scaler_path)
        logger.info("Scaler saved successfully")

    def save_feature_mapping(self, mapping_path: Path = settings.FEATURE_NAMES_PATH) -> None:
        """Save feature column names."""
        logger.info(f"Saving feature mapping to {mapping_path}")
        feature_names = {
            "columns": self.scaler.get_feature_columns(),
            "label_mapping": self.reverse_label_mapping,
        }
        joblib.dump(feature_names, mapping_path)
        logger.info("Feature mapping saved successfully")

    @staticmethod
    def load_scaler(scaler_path: Path = settings.SCALER_PATH) -> FeatureNormalizer:
        """Load fitted scaler."""
        logger.info(f"Loading scaler from {scaler_path}")
        scaler = joblib.load(scaler_path)
        logger.info("Scaler loaded successfully")
        return scaler

    @staticmethod
    def load_feature_mapping(mapping_path: Path = settings.FEATURE_NAMES_PATH) -> dict:
        """Load feature column names."""
        logger.info(f"Loading feature mapping from {mapping_path}")
        mapping = joblib.load(mapping_path)
        logger.info("Feature mapping loaded successfully")
        return mapping
