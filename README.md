# AI-based Rockfall Prediction and Alert System

This project builds a simple end-to-end machine learning pipeline to predict rockfall events from the Kaggle "Global Landslide Data" dataset and prints an alert if the predicted probability exceeds a threshold.

Dataset: https://www.kaggle.com/datasets/kazushiadachi/global-landslide-data

Assumptions:
- The CSV is saved at `data/landslides.csv` relative to the project root.

## Features and Target
- Features used: `date`, `location`, `landslide_size`, `trigger`, `longitude`, `latitude`, `fatalities`
- Target: `rockfall_event` derived from `landslide_type` (1 if `landslide_type == "Rockfall"`, else 0)

## Environment Setup

1. Create and activate a virtual environment (recommended):
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Run

```bash
python run_rockfall.py
```

The script will:
- Load and preprocess the dataset
- Split into train/test
- Train a RandomForest model by default (configurable to Logistic Regression)
- Print accuracy, precision, recall, and F1 score
- Print confusion matrix and classification report; save diagnostics to `outputs/`
- Show a sample prediction on a test row and print an alert if probability > 0.7

## Project Structure

```
.
├── data/
│   └── landslides.csv            # Place the dataset here
├── src/
│   └── rockfall_pipeline.py      # Modular pipeline and utilities
├── run_rockfall.py               # Entry point: trains, evaluates, demo alert
├── requirements.txt
└── README.md
```

## Data Download (Kaggle CLI)

If `data/landslides.csv` is missing, `run_rockfall.py` will attempt to download the dataset using the Kaggle CLI (if configured). To enable this on Windows:

1. Install Kaggle CLI:
   ```powershell
   pip install kaggle
   ```
2. Configure credentials:
   - Log in to Kaggle → Account → Create New API Token.
   - Save the downloaded `kaggle.json` to:
     ```
     %USERPROFILE%\.kaggle\kaggle.json
     ```
3. Run the pipeline again:
   ```powershell
   python run_rockfall.py
   ```

Alternatively, download manually:
```powershell
kaggle datasets download -d kazushiadachi/global-landslide-data -p data --unzip
```
Ensure the CSV is named `landslides.csv` under `data/`.

## Outputs

Artifacts saved to the `outputs/` directory after a run:
- `metrics.json` — accuracy, precision, recall, F1
- `confusion_matrix.json` — 2x2 matrix for [non-rockfall, rockfall] x [pred 0, pred 1]
- `classification_report.txt` — precision/recall/F1 per class and macro/micro averages
- `proba_train.png`, `proba_test.png` — probability histograms
- `model.joblib` — trained sklearn pipeline (preprocessor + model)

## Notes
- The pipeline handles missing values and encodes categorical features using `OneHotEncoder`.
- The `date` column is converted to datetime and decomposed into `year`, `month`, and `day` features.
- If any required columns are missing, a clear error is raised.
