"""
Training script for ML model.
Run: python -m scripts.train_model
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

logger = logging.getLogger(__name__)


async def main():
    """Run training pipeline."""
    logger.info("=" * 80)
    logger.info("TRAINING SCRIPT STARTED")
    logger.info("=" * 80)

    try:
        # Initialize database
        logger.info("\nInitializing database...")
        await init_db()

        # Run training pipeline
        pipeline = TrainingPipeline()
        result = pipeline.run(settings.DATA_RAW_DIR)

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
