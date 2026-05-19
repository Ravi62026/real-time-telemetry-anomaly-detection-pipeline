"""
Shared utility functions.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List

import numpy as np
import pandas as pd


def generate_id() -> str:
    """Generate a unique ID."""
    return str(uuid.uuid4())


def get_timestamp() -> datetime:
    """Get current UTC timestamp."""
    return datetime.utcnow()


def dict_to_object(data: Dict[str, Any]) -> Any:
    """Convert dictionary to object with attribute access."""

    class DictObject:
        def __init__(self, d):
            self.__dict__.update(d)

    return DictObject(data)


def sanitize_value(value: Any) -> Any:
    """Sanitize a value for JSON serialization."""
    if isinstance(value, (np.integer, np.floating)):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if pd.isna(value):
        return None
    return value


def sanitize_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize dictionary for JSON serialization."""
    return {k: sanitize_value(v) for k, v in data.items()}


def batch_generator(items: List[Any], batch_size: int):
    """Generate batches from a list."""
    for i in range(0, len(items), batch_size):
        yield items[i : i + batch_size]


def chunk_dataframe(df: pd.DataFrame, chunk_size: int):
    """Generate chunks from a DataFrame."""
    for i in range(0, len(df), chunk_size):
        yield df.iloc[i : i + chunk_size]
