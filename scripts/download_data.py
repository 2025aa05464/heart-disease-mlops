"""Download the UCI Heart Disease (Cleveland) dataset into data/raw/.

Usage:
    python scripts/download_data.py            # skip if file already exists
    python scripts/download_data.py --force    # re-download
"""
import argparse
import hashlib
import sys
from pathlib import Path

import requests

sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.config import DATA_URL, RAW_DIR, RAW_FILE  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(force: bool = False) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if RAW_FILE.exists() and not force:
        print(f"[skip] {RAW_FILE.name} already present")
        return RAW_FILE

    print(f"[download] {DATA_URL}")
    resp = requests.get(DATA_URL, timeout=30)
    resp.raise_for_status()
    RAW_FILE.write_bytes(resp.content)

    n_rows = len(resp.text.strip().splitlines())
    print(f"[ok] saved {RAW_FILE} | rows={n_rows} | sha256={sha256(RAW_FILE)[:12]}")
    return RAW_FILE


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="re-download even if present")
    download(parser.parse_args().force)
