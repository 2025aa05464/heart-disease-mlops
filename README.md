# Heart Disease MLOps

End-to-end MLOps pipeline for the UCI Heart Disease (Cleveland) dataset.

## Task 1 — Data acquisition & EDA

```bash
pip install -r requirements.txt
python scripts/download_data.py      # -> data/raw/processed.cleveland.data
python src/data_prep.py              # -> data/processed/heart_clean.csv
python scripts/eda.py                # -> reports/figures/*.png, reports/eda_summary.md
```

**Cleaning:** `?` -> NaN (`ca`, `thal`), drop duplicates, mode/median imputation,
int casting for coded columns, target binarized (`num > 0` -> 1), clinical range checks.
