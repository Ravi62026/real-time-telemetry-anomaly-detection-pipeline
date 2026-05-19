from pathlib import Path
"""
Data loading from CSV files.
Handles CICIDS2017 dataset with multiple CSV files.
"""

import logging
from pathlib import Path
from typing import Tuple, List

import pandas as pd
import numpy as np

from src.common.exceptions import DataProcessingException
from src.common.utils import chunk_dataframe
from src.config.settings import settings

logger = logging.getLogger(__name__)


class DataLoader:
    """Load CICIDS2017 CSV files."""

    EXPECTED_COLUMNS = [
        " Destination Port",
        " Flow Duration",
        " Total Fwd Packets",
        " Total Backward Packets",
        " Total Length of Fwd Packets",
        " Total Length of Bwd Packets",
        " Fwd Packet Length Max",
        " Fwd Packet Length Min",
        " Fwd Packet Length Mean",
        " Fwd Packet Length Std",
        " Bwd Packet Length Max",
        " Bwd Packet Length Min",
        " Bwd Packet Length Mean",
        " Bwd Packet Length Std",
        " Flow Bytes/s",
        " Flow Packets/s",
        " Flow IAT Mean",
        " Flow IAT Std",
        " Flow IAT Max",
        " Flow IAT Min",
        " Fwd IAT Total",
        " Fwd IAT Mean",
        " Fwd IAT Std",
        " Fwd IAT Max",
        " Fwd IAT Min",
        " Bwd IAT Total",
        " Bwd IAT Mean",
        " Bwd IAT Std",
        " Bwd IAT Max",
        " Bwd IAT Min",
        " Fwd PSH Flags",
        " Bwd PSH Flags",
        " Fwd URG Flags",
        " Bwd URG Flags",
        " Fwd Header Length",
        " Bwd Header Length",
        " Fwd Packets/s",
        " Bwd Packets/s",
        " Min Packet Length",
        " Max Packet Length",
        " Packet Length Mean",
        " Packet Length Std",
        " Packet Length Variance",
        "FIN Flag Count",
        " SYN Flag Count",
        " RST Flag Count",
        " PSH Flag Count",
        " ACK Flag Count",
        " URG Flag Count",
        " CWE Flag Count",
        " ECE Flag Count",
        " Down/Up Ratio",
        " Average Packet Size",
        " Avg Fwd Segment Size",
        " Avg Bwd Segment Size",
        " Fwd Header Length",
        " Fwd Avg Bytes/Bulk",
        " Fwd Avg Packets/Bulk",
        " Fwd Avg Bulk Rate",
        " Bwd Avg Bytes/Bulk",
        " Bwd Avg Packets/Bulk",
        " Bwd Avg Bulk Rate",
        "Subflow Fwd Packets",
        "Subflow Fwd Bytes",
        "Subflow Bwd Packets",
        "Subflow Bwd Bytes",
        "Init_Win_bytes_forward",
        "Init_Win_bytes_backward",
        "act_data_pkt_fwd",
        "min_seg_size_forward",
        " Active Mean",
        " Active Std",
        " Active Max",
        " Active Min",
        " Idle Mean",
        " Idle Std",
        " Idle Max",
        " Idle Min",
        " Label",
    ]

    @staticmethod
    def load_csv_file(file_path: Path) -> pd.DataFrame:
        """Load a single CSV file."""
        logger.info(f"Loading CSV file: {file_path}")
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Loaded {len(df)} rows from {file_path.name}")
            return df
        except Exception as e:
            raise DataProcessingException(f"Failed to load CSV file {file_path}: {str(e)}")

    @staticmethod
    def load_all_csv_files(data_dir: Path) -> pd.DataFrame:
        """Load and merge all CSV files from a directory."""
        logger.info(f"Loading all CSV files from {data_dir}")

        # Convert to Path if string is passed
        if isinstance(data_dir, str):
            data_dir = Path(data_dir)

        csv_files = sorted(Path(data_dir).glob("*.csv"))
        if not csv_files:
            raise DataProcessingException(f"No CSV files found in {data_dir}")

        logger.info(f"Found {len(csv_files)} CSV files")

        dfs = []
        for csv_file in csv_files:
            try:
                df = DataLoader.load_csv_file(csv_file)
                dfs.append(df)
            except Exception as e:
                logger.warning(f"Skipped {csv_file.name}: {str(e)}")
                continue

        if not dfs:
            raise DataProcessingException("No CSV files were successfully loaded")

        # Merge all dataframes
        merged_df = pd.concat(dfs, ignore_index=True)
        logger.info(f"Merged {len(dfs)} CSV files into dataset with {len(merged_df)} rows")

        return merged_df

    @staticmethod
    def validate_columns(df: pd.DataFrame) -> bool:
        """Validate that dataframe has expected columns."""
        # Normalize column names
        df.columns = df.columns.str.strip()

        missing_cols = set(DataLoader.EXPECTED_COLUMNS) - set(df.columns)
        if missing_cols:
            logger.warning(f"Missing columns: {missing_cols}")
            return False
        return True

    @staticmethod
    def extract_label_column(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Extract label column from dataframe."""
        # Column name is normalized to lowercase with underscores
        label_col = "label"
        if label_col not in df.columns:
            raise DataProcessingException(f"Label column not found. Available columns: {df.columns.tolist()}")

        labels = df[label_col].copy()
        features = df.drop(columns=[label_col])

        logger.info(f"Extracted labels. Value counts:\n{labels.value_counts()}")
        return features, labels
