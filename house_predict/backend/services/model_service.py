"""
Model Service Layer for Beijing Housing Price Prediction System.

This module provides functions to load trained models and make price predictions.
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import List, Tuple

import numpy as np
import joblib
import pandas as pd


def _get_models_dir() -> Path:
    """Get the models directory path."""
    return Path(__file__).resolve().parent.parent / "models"


@lru_cache(maxsize=1)
def load_model() -> Tuple[object, object, List[str]]:
    """
    Load the trained decision tree model, encoder, and feature columns.

    Returns:
        Tuple containing:
            - model: Trained DecisionTreeRegressor
            - encoder: Fitted OneHotEncoder
            - feature_columns: List of feature column names

    Raises:
        FileNotFoundError: If model files don't exist
    """
    models_dir = _get_models_dir()

    model_path = models_dir / "decision_tree.pkl"
    encoder_path = models_dir / "encoder.pkl"
    feature_columns_path = models_dir / "feature_columns.pkl"

    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    if not encoder_path.exists():
        raise FileNotFoundError(f"Encoder file not found: {encoder_path}")
    if not feature_columns_path.exists():
        raise FileNotFoundError(f"Feature columns file not found: {feature_columns_path}")

    model = joblib.load(model_path)
    encoder = joblib.load(encoder_path)
    feature_columns = joblib.load(feature_columns_path)

    return model, encoder, feature_columns


def predict_price(
    region: str,
    size: float,
    floor: int,
    room_num: int,
    renovation: str
) -> float:
    """
    Predict housing price based on input features.

    Args:
        region: District name (e.g., "朝阳", "东城")
        size: Area in square meters (e.g., 80)
        floor: Floor count of the building (e.g., 12)
        room_num: Number of rooms (e.g., 2)
        renovation: Renovation type (e.g., "精装", "简装", "毛坯", "其他")

    Returns:
        float: Predicted price in 万元 (ten thousand yuan)

    Raises:
        ValueError: If input validation fails
    """
    # Validate inputs
    if size <= 0:
        raise ValueError(f"Size must be positive, got {size}")
    if floor <= 0:
        raise ValueError(f"Floor must be positive, got {floor}")
    if room_num <= 0:
        raise ValueError(f"Room number must be positive, got {room_num}")
    if not region or not isinstance(region, str):
        raise ValueError("Region must be a non-empty string")
    if not renovation or not isinstance(renovation, str):
        raise ValueError("Renovation must be a non-empty string")

    # Load model artifacts (cached)
    model, encoder, feature_columns = load_model()

    # Prepare numeric features
    numeric_features = np.array([[size, floor, room_num]])

    # Prepare categorical features and encode them
    categorical_df = pd.DataFrame([[region, renovation]], columns=['region', 'renovation'])
    encoded_features = encoder.transform(categorical_df)

    # Combine features
    X = np.hstack([numeric_features, encoded_features])

    # Make prediction
    predicted_price = model.predict(X)[0]

    # Ensure price is non-negative
    predicted_price = max(0.0, float(predicted_price))

    return predicted_price


def get_available_regions() -> List[str]:
    """
    Get list of available regions from the training data.

    Returns:
        List of unique region names
    """
    try:
        from .data_service import load_csv, preprocess_data
        df_raw = load_csv()
        df = preprocess_data(df_raw)
        regions = sorted(df['region'].dropna().unique().tolist())
        return regions
    except Exception:
        # Fallback to hardcoded regions if data loading fails
        return [
            "东城", "丰台", "亦庄开发区", "大兴", "密云",
            "平谷", "延庆", "怀柔", "房山", "昌平",
            "朝阳", "海淀", "石景山", "西城", "通州", "门头沟", "顺义"
        ]


def get_available_renovations() -> List[str]:
    """
    Get list of available renovation types.

    Returns:
        List of renovation types
    """
    return ["精装", "简装", "毛坯", "其他"]
