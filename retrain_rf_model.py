import os
import joblib
import pandas as pd
from src.rockfall_pipeline import (
    load_data,
    preprocess,
    build_preprocessor,
    build_model,
    build_pipeline,
    train_model,
    evaluate_model
)

def retrain_random_forest():
    csv_path = os.path.join("data", "landslides.csv")
    models_dir = os.path.join("models")
    rf_model_path = os.path.join(models_dir, "Rockfall_RandomForest_Model.pkl")
    
    print(f"Loading data from {csv_path}...")
    try:
        df = load_data(csv_path)
    except FileNotFoundError:
        print(f"Error: {csv_path} not found. Ensure data exists.")
        return

    print("Preprocessing data...")
    X, y = preprocess(df)
    
    print("Building pipeline...")
    preprocessor = build_preprocessor(X)
    rf_model = build_model(model_type="rf")
    pipeline = build_pipeline(preprocessor, rf_model)
    
    print("Training Random Forest Model...")
    pipeline = train_model(pipeline, X, y)
    
    # Evaluate (Optional, just to see if it works)
    metrics = evaluate_model(pipeline, X, y) # Evaluating on train data for simplicity here
    print(f"Training Metrics: {metrics}")
    
    os.makedirs(models_dir, exist_ok=True)
    print(f"Saving model to {rf_model_path}...")
    joblib.dump(pipeline, rf_model_path)
    print("✅ Model saved successfully.")

if __name__ == "__main__":
    retrain_random_forest()
