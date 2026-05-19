"""
Streaming event simulator.
Simulates real-time network traffic by reading CSV gradually.
"""

import asyncio
import logging
from pathlib import Path
from typing import AsyncIterator, Optional
from datetime import datetime

import pandas as pd

from src.common.exceptions import StreamingException
from src.common.utils import generate_id
from src.config.settings import settings

logger = logging.getLogger(__name__)


class StreamingSimulator:
    """Simulate real-time data streaming from CSV files."""

    def __init__(self, batch_size: int = settings.STREAMING_BATCH_SIZE, 
                 delay_ms: float = settings.STREAMING_DELAY_MS):
        """Initialize simulator.

        Args:
            batch_size: Number of rows per batch
            delay_ms: Delay between batches in milliseconds
        """
        self.batch_size = batch_size
        self.delay_sec = delay_ms / 1000.0
        self.is_running = False

    async def stream_csv(
        self, csv_path: Path, max_rows: Optional[int] = None
    ) -> AsyncIterator[dict]:
        """Stream data from CSV file.

        Args:
            csv_path: Path to CSV file
            max_rows: Maximum rows to stream (None for all)

        Yields:
            Dictionary with row data and metadata
        """
        logger.info(f"Starting stream from {csv_path.name}")

        try:
            # Load CSV
            df = pd.read_csv(csv_path)
            logger.info(f"Loaded {len(df)} rows from {csv_path.name}")

            if max_rows:
                df = df.head(max_rows)

            # Stream batches
            for i in range(0, len(df), self.batch_size):
                if not self.is_running:
                    logger.info("Stream interrupted")
                    break

                batch = df.iloc[i : i + self.batch_size]

                for _, row in batch.iterrows():
                    event = {
                        "event_id": generate_id(),
                        "source": csv_path.name,
                        "timestamp": datetime.utcnow().isoformat(),
                        "data": row.to_dict(),
                    }

                    yield event

                    # Delay between events
                    await asyncio.sleep(self.delay_sec)

            logger.info(f"Stream complete for {csv_path.name}")

        except Exception as e:
            logger.error(f"Streaming error: {str(e)}")
            raise StreamingException(f"Failed to stream {csv_path}: {str(e)}")

    async def stream_all_csv(
        self, data_dir: Path = settings.DATA_PROCESSED_DIR, max_rows_per_file: Optional[int] = None
    ) -> AsyncIterator[dict]:
        """Stream data from all CSV files in directory.

        Args:
            data_dir: Directory containing CSV files
            max_rows_per_file: Max rows per file

        Yields:
            Dictionary with event data
        """
        csv_files = sorted(data_dir.glob("*.csv"))
        if not csv_files:
            raise StreamingException(f"No CSV files in {data_dir}")

        logger.info(f"Found {len(csv_files)} CSV files")

        for csv_file in csv_files:
            logger.info(f"Streaming file: {csv_file.name}")
            async for event in self.stream_csv(csv_file, max_rows_per_file):
                yield event

    def start(self) -> None:
        """Start streaming."""
        self.is_running = True
        logger.info("Streaming simulator started")

    def stop(self) -> None:
        """Stop streaming."""
        self.is_running = False
        logger.info("Streaming simulator stopped")
