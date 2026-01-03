"""
rockfall_pipeline.py

Modular pipeline for loading, preprocessing, training, evaluating, and predicting
rockfall events from the Global Landslide Data dataset.

Assumptions:
- CSV located at data/landslides.csv

This module focuses on binary classification of rockfall events using features:
- date, location, landslide_size, trigger, longitude, latitude, fatalities
- target (created): rockfall_event (1 if landslide_type == 'Rockfall', else 0)

The date column is expanded into year, month, day numeric features.
Categorical features are one-hot encoded. Numeric features are imputed and scaled.

The module exposes high-level functions used by run_rockfall.py
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, Optional, Dict, Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)


REQUIRED_COLUMNS = [
    "date",
    "location",
    "landslide_size",
    "trigger",
    "longitude",
    "latitude",
    "fatalities",
    "landslide_type",  # required for creating target
]

FEATURE_COLUMNS = [
    "date",
    "location",
    "landslide_size",
    "trigger",
    "longitude",
    "latitude",
    "fatalities",
]

TARGET_COLUMN = "rockfall_event"


@dataclass
class DatasetSplits:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series


def load_data(csv_path: str) -> pd.DataFrame:
    """Load the dataset from the given CSV path.

    Raises a clear error if the file is missing.
    """
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError as e:
        raise FileNotFoundError(
            f"Dataset not found at '{csv_path}'. Ensure the file exists."
        ) from e
    return df


def ensure_required_columns(df: pd.DataFrame) -> None:
    """Validate that all required columns are present in the DataFrame.

    Raises:
        ValueError: if required columns are missing.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            "The dataset is missing required columns: " + ", ".join(missing)
        )


def preprocess(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    """Preprocess the raw dataframe and return X (features) and y (target).

    Steps:
    - Ensure required columns
    - Convert date to datetime and expand into year, month, day
    - Create binary target rockfall_event from landslide_type
    - Select and return features
    """
    ensure_required_columns(df)

    # Convert date to datetime safely
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    # Extract date parts; keep numeric features
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    # Create target
    df[TARGET_COLUMN] = (df["landslide_type"].astype(str).str.strip().str.lower() == "rockfall").astype(int)

    X = df[FEATURE_COLUMNS + ["year", "month", "day"]].copy()
    y = df[TARGET_COLUMN].copy()

    return X, y

def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    """Build a ColumnTransformer for preprocessing numeric and categorical features.

    - Numeric: impute median, then scale
    - Categorical: impute most_frequent, then OneHotEncode (ignore unknown)
    The encoder returns dense output and the ColumnTransformer is configured to
    return a dense matrix. This ensures compatibility with tree-based models
    like RandomForest that expect dense input.
    """
    categorical_features = ["location", "landslide_size", "trigger"]
    numeric_features = ["longitude", "latitude", "fatalities", "year", "month", "day"]

    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ],
        remainder="drop",
        sparse_threshold=0.0,
    )

    return preprocessor

def split_data(X: pd.DataFrame, y: pd.Series, test_size: float = 0.2, random_state: int = 42) -> DatasetSplits:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    return DatasetSplits(X_train, X_test, y_train, y_test)

def build_model(model_type: str = "logreg", random_state: int = 42) -> Any:
    """Create a classification model.

    Args:
        model_type: 'logreg' (default) or 'rf'
    """
    if model_type == "rf":
        model = RandomForestClassifier(
            n_estimators=300,
            max_depth=None,
            n_jobs=-1,
            random_state=random_state,
        )
    else:
        # Logistic Regression; use lbfgs solver and a higher max_iter for convergence
        model = LogisticRegression(max_iter=1000)
    return model


def build_pipeline(preprocessor: ColumnTransformer, model: Any) -> Pipeline:
    """Combine preprocessor and model into a single sklearn Pipeline."""
    clf = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model),
    ])
    return clf


def train_model(pipeline: Pipeline, X_train: pd.DataFrame, y_train: pd.Series) -> Pipeline:
    """Fit the pipeline on the training data."""
    pipeline.fit(X_train, y_train)
    return pipeline


def evaluate_model(pipeline: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:
    """Compute evaluation metrics on test data."""
    y_pred = pipeline.predict(X_test)
    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred, zero_division=0)),
        "recall": float(recall_score(y_test, y_pred, zero_division=0)),
        "f1": float(f1_score(y_test, y_pred, zero_division=0)),
    }
    return metrics


def predict_proba(pipeline: Pipeline, X: pd.DataFrame) -> np.ndarray:
    """Get predicted probabilities for the positive class (rockfall_event=1)."""
    # Some classifiers may not support predict_proba; handle gracefully
    if hasattr(pipeline, "predict_proba"):
        proba = pipeline.predict_proba(X)[:, 1]
    else:
        # Fallback: decision_function mapped via sigmoid-like scaling
        if hasattr(pipeline, "decision_function"):
            scores = pipeline.decision_function(X)
            proba = 1 / (1 + np.exp(-scores))
        else:
            # Last resort: use predictions as probabilities (0/1)
            proba = pipeline.predict(X)
    return proba


def diagnostics(pipeline: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, Any]:
    """Return confusion matrix and classification report on test data.

    Returns a dict with keys:
    - 'y_pred': np.ndarray of predictions
    - 'confusion_matrix': 2x2 numpy array
    - 'classification_report': str
    """
    y_pred = pipeline.predict(X_test)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    report = classification_report(
        y_test,
        y_pred,
        target_names=["non-rockfall", "rockfall"],
        zero_division=0,
    )
    return {
        "y_pred": y_pred,
        "confusion_matrix": cm,
        "classification_report": report,
    }


def alert_message(prob: float, threshold: float = 0.7) -> str:
    """Return alert message based on probability threshold."""
    if prob > threshold:
        return "🚨 ALERT: Rockfall Risk Detected!"
    return "✅ Safe."
