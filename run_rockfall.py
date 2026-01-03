"""
run_rockfall.py

Entry point to train, evaluate, and demo the Rockfall Prediction and Alert System.

Usage:
    python run_rockfall.py

Assumes dataset exists at: data/landslides.csv
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from joblib import dump

from src.rockfall_pipeline import (
    load_data,
    preprocess,
    build_preprocessor,
    split_data,
    build_model,
    build_pipeline,
    train_model,
    evaluate_model,
    predict_proba,
    alert_message,
    diagnostics,
)


def attempt_kaggle_download(data_dir: Path) -> bool:
    """Attempt to download and unzip the dataset via Kaggle CLI.

    Requires:
      - `kaggle` CLI installed (pip install kaggle)
      - Credentials configured at %USERPROFILE%\.kaggle\kaggle.json on Windows

    Returns True if `landslides.csv` is present after the attempt.
    """
    kaggle_exe = shutil.which("kaggle")
    if kaggle_exe is None:
        print("Kaggle CLI not found. Install with: pip install kaggle")
        print("Then place your kaggle.json at %USERPROFILE%\\.kaggle\\kaggle.json")
        return False

    print("Attempting Kaggle download: kazushiadachi/global-landslide-data ...")
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                kaggle_exe,
                "datasets",
                "download",
                "-d",
                "kazushiadachi/global-landslide-data",
                "-p",
                str(data_dir),
                "--unzip",
            ],
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"Kaggle CLI download failed: {e}")
        return False

    # Ensure a CSV file exists at landslides.csv; rename if needed
    target_csv = data_dir / "landslides.csv"
    if target_csv.exists():
        return True
    csv_candidates = list(data_dir.glob("*.csv"))
    if csv_candidates:
        try:
            csv_candidates[0].rename(target_csv)
            print(f"Renamed {csv_candidates[0].name} -> {target_csv.name}")
            return True
        except Exception as e:
            print(f"Failed to rename downloaded CSV: {e}")
            return False
    print("No CSV found after download. Please check the downloaded files.")
    return False


def main() -> None:
    # Prepare outputs directory
    outputs_dir = Path("outputs")
    outputs_dir.mkdir(parents=True, exist_ok=True)

    # 1) Load dataset
    csv_path = Path("data/landslides.csv")
    # Ensure data directory exists
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if not csv_path.exists():
        print(f"Expected dataset not found at: {csv_path}")
        print("\nAttempting to download via Kaggle CLI (if configured)...")
        if not attempt_kaggle_download(csv_path.parent):
            print("\nPlease place the Kaggle 'Global Landslide Data' CSV as 'data/landslides.csv'.")
            print("Dataset link: https://www.kaggle.com/datasets/kazushiadachi/global-landslide-data")
            print("\nRequired columns include:")
            print("  date, location, landslide_size, trigger, longitude, latitude, fatalities, landslide_type")
            print("\nOnce the file is in place, re-run:")
            print("  python run_rockfall.py")
            return
    print(f"Loading dataset from: {csv_path}")
    df = load_data(str(csv_path))
    print(f"Loaded {len(df)} records. Columns: {list(df.columns)}\n")

    # 2) Preprocess
    print("Preprocessing data (creating target, expanding date)...")
    X, y = preprocess(df)
    print(f"Features shape: {X.shape}, Target positive rate: {y.mean():.3f}\n")

    # 3) Split
    print("Splitting into train/test (80/20)...")
    splits = split_data(X, y, test_size=0.2, random_state=42)

    # 4) Build model pipeline
    print("Building preprocessing and model pipeline...")
    preprocessor = build_preprocessor(splits.X_train)
    model = build_model(model_type="rf", random_state=42)  # default to RandomForest
    pipeline = build_pipeline(preprocessor, model)

    # 5) Train and evaluate
    print("Training model...")
    pipeline = train_model(pipeline, splits.X_train, splits.y_train)

    print("Evaluating on test set...")
    metrics = evaluate_model(pipeline, splits.X_test, splits.y_test)
    print("Results:")
    for k, v in metrics.items():
        print(f"  {k.capitalize():<10}: {v:.4f}")
    print()

    # Save metrics
    metrics_path = outputs_dir / "metrics.json"
    with metrics_path.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print(f"Saved metrics to: {metrics_path}")

    # Diagnostics: confusion matrix and classification report
    print("Diagnostics:")
    diag = diagnostics(pipeline, splits.X_test, splits.y_test)
    print("Confusion matrix [rows: non-rockfall, rockfall; cols: predicted 0/1]:")
    print(diag["confusion_matrix"])  # numpy array
    print("Classification report:")
    print(diag["classification_report"])  # string

    # Save diagnostics
    cm_path = outputs_dir / "confusion_matrix.json"
    with cm_path.open("w", encoding="utf-8") as f:
        json.dump(diag["confusion_matrix"].tolist(), f, indent=2)
    cr_path = outputs_dir / "classification_report.txt"
    with cr_path.open("w", encoding="utf-8") as f:
        f.write(diag["classification_report"]) 
    print(f"Saved confusion matrix to: {cm_path}")
    print(f"Saved classification report to: {cr_path}")

    # Save model
    model_path = outputs_dir / "model.joblib"
    dump(pipeline, model_path)
    print(f"Saved trained model to: {model_path}\n")

    # Probability histograms for train and test
    print("Generating probability histograms...")
    proba_train = predict_proba(pipeline, splits.X_train)
    proba_test = predict_proba(pipeline, splits.X_test)

    def plot_hist(proba: np.ndarray, title: str, path: Path) -> None:
        plt.figure(figsize=(6, 4))
        plt.hist(proba, bins=20, alpha=0.8, color="#1f77b4", edgecolor="black")
        plt.title(title)
        plt.xlabel("Predicted Probability of Rockfall")
        plt.ylabel("Frequency")
        plt.tight_layout()
        plt.savefig(path, dpi=150)
        plt.close()

    plot_hist(proba_train, "Train Set Rockfall Probability", outputs_dir / "proba_train.png")
    plot_hist(proba_test, "Test Set Rockfall Probability", outputs_dir / "proba_test.png")
    print(f"Saved probability histograms to: {outputs_dir / 'proba_train.png'} and {outputs_dir / 'proba_test.png'}\n")

    # 6) Alert system demo using a sample test row
    print("Demo: Alert system on a sample test row")
    if len(splits.X_test) == 0:
        print("Test set is empty, cannot demo prediction.")
        return

    sample = splits.X_test.iloc[[0]]  # keep as DataFrame
    proba = predict_proba(pipeline, sample)[0]
    pred = int(proba >= 0.5)

    print("Sample input (sanitized):")
    print(sample.to_dict(orient="records")[0])
    print(f"Predicted rockfall probability: {proba:.4f}")
    print(f"Predicted class (>=0.5): {pred}")

    # 7) Alert threshold
    message = alert_message(prob=proba, threshold=0.7)
    print(message)


if __name__ == "__main__":
    main()
