"""Load, validate and clean the raw Cleveland file -> data/processed/heart_clean.csv.

Cleaning steps:
  1. Read headerless file, assign column names.
  2. Convert '?' to NaN (only `ca` and `thal` have them in this file).
  3. Drop exact duplicate rows.
  4. Impute: categorical -> mode, numeric -> median.
     (Training pipeline also has an imputer, so the served API copes with
      missing fields at inference time too.)
  5. Cast integer-coded columns to int.
  6. Binarize target: num 0 -> 0, num 1-4 -> 1.
  7. Flag (don't drop) values outside plausible clinical ranges.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.config import (  # noqa: E402
    BINARY_COLS, CATEGORICAL_COLS, CLEAN_FILE, COLUMNS, NUMERIC_COLS,
    RAW_FILE, TARGET, VALID_RANGES,
)


def load_raw(path: Path = RAW_FILE) -> pd.DataFrame:
    df = pd.read_csv(path, header=None, names=COLUMNS, na_values="?")
    if df.shape[1] != len(COLUMNS):
        raise ValueError(f"Expected {len(COLUMNS)} columns, got {df.shape[1]}")
    return df


def missing_report(df: pd.DataFrame) -> pd.Series:
    miss = df.isna().sum()
    return miss[miss > 0]


def out_of_range(df: pd.DataFrame) -> pd.DataFrame:
    """Count values outside VALID_RANGES per column (for reporting)."""
    rows = []
    for col, (lo, hi) in VALID_RANGES.items():
        bad = ((df[col] < lo) | (df[col] > hi)).sum()
        rows.append({"column": col, "min_allowed": lo, "max_allowed": hi, "n_outside": int(bad)})
    return pd.DataFrame(rows)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy().drop_duplicates().reset_index(drop=True)

    for col in CATEGORICAL_COLS + BINARY_COLS:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].mode().iloc[0])
    for col in NUMERIC_COLS:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    for col in CATEGORICAL_COLS + BINARY_COLS:
        df[col] = df[col].astype(int)

    df[TARGET] = (df["num"] > 0).astype(int)
    df = df.drop(columns=["num"])

    assert df.isna().sum().sum() == 0, "NaNs remain after cleaning"
    assert set(df[TARGET].unique()) <= {0, 1}, "Target is not binary"
    return df


def run() -> pd.DataFrame:
    raw = load_raw()
    print(f"[raw] shape={raw.shape}")
    print(f"[raw] missing:\n{missing_report(raw).to_string() or 'none'}")

    df = clean(raw)
    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False)

    print(f"[clean] shape={df.shape} -> {CLEAN_FILE}")
    print(f"[clean] class balance:\n{df[TARGET].value_counts(normalize=True).round(3).to_string()}")
    print(f"[clean] out-of-range check:\n{out_of_range(df).to_string(index=False)}")
    return df


if __name__ == "__main__":
    np.random.seed(42)
    run()
