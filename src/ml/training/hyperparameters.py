"""
Hyperparameter definitions for ML models.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class RandomForestParams:
    """RandomForest hyperparameters."""

    n_estimators: int = 100
    max_depth: Optional[int] = 20
    min_samples_split: int = 5
    min_samples_leaf: int = 2
    max_features: str = "sqrt"
    criterion: str = "gini"
    random_state: int = 42
    n_jobs: int = -1

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "n_estimators": self.n_estimators,
            "max_depth": self.max_depth,
            "min_samples_split": self.min_samples_split,
            "min_samples_leaf": self.min_samples_leaf,
            "max_features": self.max_features,
            "criterion": self.criterion,
            "random_state": self.random_state,
            "n_jobs": self.n_jobs,
        }


@dataclass
class IsolationForestParams:
    """IsolationForest hyperparameters."""

    n_estimators: int = 100
    max_samples: str = "auto"
    contamination: float = 0.1
    random_state: int = 42
    n_jobs: int = -1

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "n_estimators": self.n_estimators,
            "max_samples": self.max_samples,
            "contamination": self.contamination,
            "random_state": self.random_state,
            "n_jobs": self.n_jobs,
        }
