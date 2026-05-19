"""
Sampled training script for ML model - handles large datasets with limited memory.
Run: python scripts/train_model_sampled.py
"""

import sys
import asyncio
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config.settings import settings
from src.config.logging_config import setup_logging
from src.pipeline.training_pipeline import TrainingPipeline
from src.app.database.connection import init_db
from src.app.services.metrics_service import MetricsService
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import pandas as pd

logger = logging.getLogger(__name__)


def sample_csv_files(data_dir: Path, sample_frac: float = 0.25) -> Path:
    """Sample CSV files to reduce memory usage."""
    logger.info(f"\nSampling CSV files (frac={sample_frac})...")
    
    csv_files = list(data_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {data_dir}")
    
    logger.info(f"Found {len(csv_files)} CSV files")
    
    # Load and sample each file
    sampled_dfs = []
    for csv_file in csv_files:
        logger.info(f"  Loading {csv_file.name}...")
        df = pd.read_csv(csv_file, nrows=None)
        sampled = df.sample(frac=sample_frac, random_state=42)
        sampled_dfs.append(sampled)
        logger.info(f"    Sampled {len(sampled)} rows")
    
    # Combine samples
    combined = pd.concat(sampled_dfs, ignore_index=True)
    logger.info(f"\nTotal sampled rows: {len(combined)}")
    
    # Save combined sample
    sample_path = data_dir / "SAMPLED_DATA.csv"
    combined.to_csv(sample_path, index=False)
    logger.info(f"Saved sampled data to {sample_path}")
    
    return sample_path


def load_sampled_data(sample_path: Path) -> pd.DataFrame:
    """Load sampled CSV file."""
    logger.info(f"Loading sampled data from {sample_path}...")
    df = pd.read_csv(sample_path)
    logger.info(f"Loaded {len(df)} rows")
    return df


async def main():
    """Run training pipeline with sampled data."""
    logger.info("=" * 80)
    logger.info("SAMPLED TRAINING SCRIPT STARTED")
    logger.info("=" * 80)

    try:
        # Initialize database
        logger.info("\nInitializing database...")
        await init_db()

        # Sample data
        data_dir = Path(settings.DATA_RAW_DIR)
        sample_path = sample_csv_files(data_dir, sample_frac=0.25)

        # Create a temporary directory with only the sampled data
        sampled_data_dir = Path("/app/data/sampled")
        sampled_data_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy sampled data to temp directory
        import shutil
        shutil.copy(sample_path, sampled_data_dir / "SAMPLED_DATA.csv")
        logger.info(f"Copied sampled data to {sampled_data_dir}")

        # Run training pipeline on sampled data only
        pipeline = TrainingPipeline()
        result = pipeline.run(str(sampled_data_dir))

        # Store metrics in database
        logger.info("\nStoring metrics in database...")
        engine = create_async_engine(settings.DATABASE_URL)
        async_session_maker = async_sessionmaker(engine, class_=AsyncSession)

        async with async_session_maker() as session:
            metrics = result["metrics"]
            await MetricsService.store_metrics(
                session=session,
                model_version=result["model_version"],
                accuracy=metrics["accuracy"],
                precision=metrics["precision"],
                recall=metrics["recall"],
                f1_score=metrics["f1_score"],
                train_samples=metrics["train_samples"],
                test_samples=metrics["test_samples"],
                feature_count=metrics["feature_count"],
                class_distribution=metrics.get("class_distribution"),
                training_duration_sec=metrics.get("training_duration_sec"),
                hyperparameters={
                    "n_estimators": settings.N_ESTIMATORS,
                    "max_depth": settings.MAX_DEPTH,
                    "sample_fraction": 0.25,
                },
            )

        await engine.dispose()

        logger.info("\n" + "=" * 80)
        logger.info("TRAINING COMPLETED SUCCESSFULLY")
        logger.info(f"Model Version: {result['model_version']}")
        logger.info(f"Model Path: {result['model_path']}")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"Training failed: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    setup_logging()
    asyncio.run(main())
