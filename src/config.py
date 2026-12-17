"""Central config: paths, column names and feature groups (single source of truth)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
FIG_DIR = ROOT / "reports" / "figures"

RAW_FILE = RAW_DIR / "processed.cleveland.data"
CLEAN_FILE = PROCESSED_DIR / "heart_clean.csv"

DATA_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "heart-disease/processed.cleveland.data"
)

# UCI file has no header -> 14 columns in this order
COLUMNS = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num",
]
TARGET = "target"  # binary: 0 = no disease, 1 = disease (num 1-4)

NUMERIC_COLS = ["age", "trestbps", "chol", "thalach", "oldpeak"]
BINARY_COLS = ["sex", "fbs", "exang"]
CATEGORICAL_COLS = ["cp", "restecg", "slope", "ca", "thal"]

# Human-readable labels, used only for EDA plots
LABELS = {
    "sex": {0: "female", 1: "male"},
    "cp": {1: "typical angina", 2: "atypical angina", 3: "non-anginal", 4: "asymptomatic"},
    "fbs": {0: "<=120", 1: ">120"},
    "restecg": {0: "normal", 1: "ST-T abnormal", 2: "LV hypertrophy"},
    "exang": {0: "no", 1: "yes"},
    "slope": {1: "up", 2: "flat", 3: "down"},
    "thal": {3: "normal", 6: "fixed defect", 7: "reversible defect"},
    TARGET: {0: "no disease", 1: "disease"},
}

# Plausible clinical ranges, used for sanity checks
VALID_RANGES = {
    "age": (18, 100),
    "trestbps": (70, 250),
    "chol": (100, 650),
    "thalach": (60, 230),
    "oldpeak": (0, 7),
}
