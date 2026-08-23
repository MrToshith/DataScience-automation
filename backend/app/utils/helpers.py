import os
import math
import json
import numpy as np
import pandas as pd
from typing import Any
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
STORAGE_DIR = BASE_DIR / "storage"
DATASETS_DIR = STORAGE_DIR / "datasets"
SAMPLES_DIR = STORAGE_DIR / "samples"
RUNS_DIR = STORAGE_DIR / "runs"
MODELS_DIR = STORAGE_DIR / "models"

for directory in [STORAGE_DIR, DATASETS_DIR, SAMPLES_DIR, RUNS_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def sanitize_for_json(obj: Any) -> Any:
    """
    Recursively converts numpy types, NaNs, infinities, and Pandas objects
    into standard Python JSON-compliant types.
    """
    if obj is None:
        return None
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        if math.isnan(obj) or np.isnan(obj):
            return None
        if math.isinf(obj) or np.isinf(obj):
            return "Infinity" if obj > 0 else "-Infinity"
        return round(float(obj), 4)
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (str,)):
        return obj
    if isinstance(obj, (np.ndarray, list, tuple)):
        return [sanitize_for_json(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): sanitize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, pd.Series):
        return sanitize_for_json(obj.to_dict())
    if isinstance(obj, pd.DataFrame):
        return sanitize_for_json(obj.to_dict(orient="records"))
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return str(obj)


def save_json(filepath: Path, data: dict) -> None:
    sanitized = sanitize_for_json(data)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(sanitized, f, indent=2, default=str)


def load_json(filepath: Path) -> dict:
    if not filepath.exists():
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
