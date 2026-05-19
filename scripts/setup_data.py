"""
Setup script to prepare raw data for training.
Copies CSV files from CICIDS2017 dataset.
"""

import sys
import shutil
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config.settings import settings
from src.config.logging_config import setup_logging

logger = logging.getLogger(__name__)


def copy_dataset():
    """Copy dataset CSV files to data/raw directory."""
    
    source_dir = Path("/Users/ravishankar/Desktop/anomaly/MachineLearningCVE")
    target_dir = settings.DATA_RAW_DIR

    logger.info(f"Source: {source_dir}")
    logger.info(f"Target: {target_dir}")

    if not source_dir.exists():
        logger.error(f"Source directory not found: {source_dir}")
        return False

    # Find CSV files
    csv_files = list(source_dir.glob("*.csv"))
    if not csv_files:
        logger.error("No CSV files found in source directory")
        return False

    logger.info(f"Found {len(csv_files)} CSV files")

    # Copy files
    for csv_file in csv_files:
        try:
            target_file = target_dir / csv_file.name
            logger.info(f"Copying {csv_file.name}...")
            shutil.copy2(csv_file, target_file)
            logger.info(f"  ✓ Copied to {target_file}")
        except Exception as e:
            logger.error(f"Failed to copy {csv_file.name}: {str(e)}")
            return False

    logger.info(f"\n✓ Successfully copied {len(csv_files)} files to {target_dir}")
    return True


if __name__ == "__main__":
    setup_logging()
    success = copy_dataset()
    sys.exit(0 if success else 1)
