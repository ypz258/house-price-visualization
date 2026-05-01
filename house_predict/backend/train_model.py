"""
Model Training Script for Beijing Housing Price Prediction System.

This script trains a Decision Tree Regressor to predict housing prices
based on features like region, area, floor count, room number, and renovation.
"""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
from sklearn.tree import DecisionTreeRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import train_test_split

# Add parent directory to path to import data_service
sys.path.insert(0, str(Path(__file__).parent / "services"))
from data_service import load_csv
import data_service


def prepare_features(df: pd.DataFrame):
    """
    Prepare features for model training.

    Args:
        df: Preprocessed DataFrame from data_service

    Returns:
        X_final: Combined numeric and encoded categorical features
        y: Target values (total_price)
        encoder: Fitted OneHotEncoder
        feature_columns: List of feature column names
    """
    # Extract features for model
    feature_df = df[['region', 'area', 'floor_count', 'room_num', 'renovation', 'total_price']].copy()

    # Drop any remaining NaN values
    feature_df = feature_df.dropna()

    # Separate features and target
    X = feature_df[['region', 'area', 'floor_count', 'room_num', 'renovation']]
    y = feature_df['total_price']

    # Define numeric and categorical columns
    numeric_cols = ['area', 'floor_count', 'room_num']
    categorical_cols = ['region', 'renovation']

    # Extract numeric features
    X_numeric = X[numeric_cols].values

    # Fit and transform categorical features using OneHotEncoder
    encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
    X_encoded = encoder.fit_transform(X[categorical_cols])

    # Combine numeric and encoded features
    X_final = np.hstack([X_numeric, X_encoded])

    # Create feature column names for alignment during prediction
    feature_columns = numeric_cols + list(encoder.get_feature_names_out(categorical_cols))

    print(f"Total samples: {len(X_final)}")
    print(f"Numeric features: {numeric_cols}")
    print(f"Categorical features: {categorical_cols}")
    print(f"Total feature columns: {len(feature_columns)}")

    return X_final, y, encoder, feature_columns


def train_model(X, y):
    """
    Train Decision Tree Regressor with train/test split.

    Args:
        X: Feature matrix
        y: Target values

    Returns:
        model: Trained DecisionTreeRegressor
        r2_score: R² score on test set
    """
    # Split data into train and test sets (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Initialize and train Decision Tree model
    model = DecisionTreeRegressor(max_depth=10, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate on test set
    r2_score = model.score(X_test, y_test)

    print(f"\nTraining set size: {len(X_train)}")
    print(f"Test set size: {len(X_test)}")
    print(f"Test R-squared score: {r2_score:.4f}")

    return model, r2_score


def save_model_artifacts(model, encoder, feature_columns, output_dir):
    """
    Save model artifacts to disk.

    Args:
        model: Trained model
        encoder: Fitted OneHotEncoder
        feature_columns: List of feature column names
        output_dir: Directory to save model files
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Save model
    model_path = os.path.join(output_dir, 'decision_tree.pkl')
    joblib.dump(model, model_path)
    print(f"\nSaved model to: {model_path}")

    # Save encoder
    encoder_path = os.path.join(output_dir, 'encoder.pkl')
    joblib.dump(encoder, encoder_path)
    print(f"Saved encoder to: {encoder_path}")

    # Save feature columns
    feature_columns_path = os.path.join(output_dir, 'feature_columns.pkl')
    joblib.dump(feature_columns, feature_columns_path)
    print(f"Saved feature columns to: {feature_columns_path}")


def main():
    """Main training pipeline."""
    print("=" * 60)
    print("Beijing Housing Price Prediction - Model Training")
    print("=" * 60)

    # Step 1: Load and preprocess data
    print("\n[1/4] Loading and preprocessing data...")
    df_raw = load_csv()
    # Clear cache and call preprocess_data without using cached version
    data_service.preprocess_data.cache_clear()
    # Create a direct call without caching
    df = data_service.preprocess_data.__wrapped__(df_raw)
    print(f"Loaded {len(df)} records after preprocessing")

    # Step 2: Prepare features
    print("\n[2/4] Preparing features...")
    X, y, encoder, feature_columns = prepare_features(df)

    # Step 3: Train model
    print("\n[3/4] Training Decision Tree model...")
    model, r2_score = train_model(X, y)

    # Step 4: Save model artifacts
    print("\n[4/4] Saving model artifacts...")
    output_dir = Path(__file__).parent / 'models'
    save_model_artifacts(model, encoder, feature_columns, output_dir)

    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print(f"Final model R-squared score: {r2_score:.4f}")
    print("=" * 60)


if __name__ == '__main__':
    main()
