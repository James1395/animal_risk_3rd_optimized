# pbi/model_api.py
"""
Thin interface for future ML integration.

Implement these functions later, and switch app.py to use them.
For now, pbi/PBI012_dummy_prob.py will still provide RNG fallback.
"""
from __future__ import annotations
from typing import Optional, Tuple
import pandas as pd

def load_training_data() -> pd.DataFrame:
    """Load your historical observations/labels for model training."""
    raise NotImplementedError

def train_model(df: pd.DataFrame):
    """Train and return a model object (e.g., sklearn, xgboost, torch)."""
    raise NotImplementedError

def save_model(model, path: str) -> None:
    """Persist model to disk (e.g., joblib, pickle)."""
    raise NotImplementedError

def load_model(path: str):
    """Load a previously saved model from disk."""
    raise NotImplementedError

def make_features(cells_df: pd.DataFrame, context: dict) -> pd.DataFrame:
    """
    Build feature rows aligned to grid cells.
    context may include species/base_date/time_of_day/horizon_days and any external layers.
    """
    raise NotImplementedError

def predict(model, features: pd.DataFrame) -> pd.Series:
    """Return probabilities in [0,1] aligned to features rows."""
    raise NotImplementedError