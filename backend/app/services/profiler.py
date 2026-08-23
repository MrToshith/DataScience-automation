import re
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from ..utils.helpers import sanitize_for_json

ID_PATTERNS = [r"^id$", r".*_id$", r"^id_.*", r"^guid$", r"^uuid$", r".*_key$", r"^index$", r"^no$", r"^number$"]
TARGET_PATTERNS = [
    r".*target.*", r".*label.*", r".*class.*", r".*churn.*", r".*status.*", r".*price.*",
    r".*sales?.*", r".*salary.*", r".*outcome.*", r".*performance.*", r".*score.*",
    r"^is_.*", r"^has_.*", r".*survived.*", r".*quality.*", r".*attrition.*",
    r".*approved.*", r".*fraud.*", r".*risk.*", r".*default.*", r".*revenue.*"
]


class ProfilerService:
    @staticmethod
    def profile_dataframe(df: pd.DataFrame, dataset_id: str = "", filename: str = "") -> Dict[str, Any]:
        num_rows, num_cols = df.shape
        total_cells = num_rows * num_cols if num_rows * num_cols > 0 else 1
        total_missing = int(df.isnull().sum().sum())
        missing_pct = round((total_missing / total_cells) * 100, 2)
        
        dup_count = int(df.duplicated().sum())
        dup_pct = round((dup_count / num_rows) * 100, 2) if num_rows > 0 else 0.0

        columns_profile = []
        target_candidates = []

        for col in df.columns:
            series = df[col]
            missing = int(series.isnull().sum())
            missing_rate = round((missing / num_rows) * 100, 2) if num_rows > 0 else 0.0
            unique_count = int(series.nunique(dropna=True))
            unique_ratio = round(unique_count / num_rows, 4) if num_rows > 0 else 0.0
            is_constant = unique_count <= 1

            # Inferred type
            inferred_type = ProfilerService._infer_column_type(series, col, num_rows, unique_count, unique_ratio)
            is_id = ProfilerService._is_id_candidate(col, series, num_rows, unique_count, unique_ratio)

            # Sample values
            valid_series = series.dropna()
            samples = [str(x) for x in valid_series.head(5).tolist()]

            # Basic stats
            stats: Dict[str, Any] = {}
            if inferred_type == "numeric":
                numeric_series = pd.to_numeric(valid_series, errors="coerce").dropna()
                if len(numeric_series) > 0:
                    stats = {
                        "min": float(numeric_series.min()),
                        "max": float(numeric_series.max()),
                        "mean": round(float(numeric_series.mean()), 4),
                        "std": round(float(numeric_series.std()), 4) if len(numeric_series) > 1 else 0.0,
                        "median": float(numeric_series.median()),
                        "skewness": round(float(numeric_series.skew()), 4) if len(numeric_series) > 2 else 0.0
                    }
            elif inferred_type in ["categorical", "boolean"]:
                top_counts = valid_series.value_counts().head(5).to_dict()
                stats = {
                    "top_categories": {str(k): int(v) for k, v in top_counts.items()},
                    "cardinality": unique_count
                }

            col_profile = {
                "name": col,
                "dtype": str(series.dtype),
                "inferred_type": inferred_type,
                "missing_count": missing,
                "missing_pct": missing_rate,
                "unique_count": unique_count,
                "unique_ratio": unique_ratio,
                "is_constant": is_constant,
                "is_id_candidate": is_id,
                "sample_values": samples,
                "stats": stats
            }
            columns_profile.append(col_profile)

            # Evaluate target candidacy
            candidate_score, cand_ptype, cand_reason = ProfilerService._evaluate_target_candidate(
                col, series, inferred_type, is_id, is_constant, num_rows, unique_count
            )
            if candidate_score > 0:
                target_candidates.append({
                    "column": col,
                    "score": candidate_score,
                    "problem_type": cand_ptype,
                    "reason": cand_reason,
                    "unique_count": unique_count
                })

        # Sort target candidates by score descending
        target_candidates.sort(key=lambda x: x["score"], reverse=True)
        detected_target = target_candidates[0]["column"] if target_candidates else (df.columns[-1] if len(df.columns) > 0 else None)
        detected_problem_type = target_candidates[0]["problem_type"] if target_candidates else "classification"

        sample_data = df.head(10).to_dict(orient="records")

        return sanitize_for_json({
            "dataset_id": dataset_id,
            "filename": filename,
            "num_rows": num_rows,
            "num_cols": num_cols,
            "total_missing_cells": total_missing,
            "missing_cells_pct": missing_pct,
            "duplicate_rows_count": dup_count,
            "duplicate_rows_pct": dup_pct,
            "columns": columns_profile,
            "sample_data": sample_data,
            "detected_target": detected_target,
            "detected_problem_type": detected_problem_type,
            "target_candidates": target_candidates
        })

    @staticmethod
    def _infer_column_type(series: pd.Series, col_name: str, num_rows: int, unique_count: int, unique_ratio: float) -> str:
        if pd.api.types.is_bool_dtype(series):
            return "boolean"
        if pd.api.types.is_datetime64_any_dtype(series):
            return "datetime"
        if pd.api.types.is_numeric_dtype(series):
            if unique_count <= 2:
                return "boolean"
            return "numeric"
        
        # Check if string column might be datetime
        if series.dtype == object:
            valid = series.dropna()
            if len(valid) > 0 and len(valid) >= min(10, num_rows):
                sample = valid.head(10)
                try:
                    pd.to_datetime(sample, format="mixed", errors="raise")
                    return "datetime"
                except Exception:
                    pass
            if unique_count <= 2:
                return "boolean"
            return "categorical"

        return "categorical"

    @staticmethod
    def _is_id_candidate(col_name: str, series: pd.Series, num_rows: int, unique_count: int, unique_ratio: float) -> bool:
        col_lower = col_name.lower().strip()
        for pat in ID_PATTERNS:
            if re.match(pat, col_lower):
                return True
        if num_rows >= 50 and unique_ratio > 0.98 and series.dtype == object:
            return True
        return False

    @staticmethod
    def _evaluate_target_candidate(
        col_name: str, series: pd.Series, inferred_type: str, is_id: bool, is_constant: bool, num_rows: int, unique_count: int
    ) -> Tuple[float, str, str]:
        if is_id or is_constant or unique_count <= 1:
            return 0.0, "unknown", "Excluded (ID or constant column)"

        col_lower = col_name.lower().strip()
        score = 10.0  # Base score

        # Check name matching
        name_matched = False
        for pat in TARGET_PATTERNS:
            if re.match(pat, col_lower):
                score += 50.0
                name_matched = True
                break

        # Problem type heuristic
        if inferred_type in ["categorical", "boolean"]:
            problem_type = "classification"
            if 2 <= unique_count <= 15:
                score += 25.0
            elif unique_count > 30:
                score -= 20.0  # High cardinality text is rarely a clean target
        elif inferred_type == "numeric":
            if unique_count <= 10 and (unique_count / max(num_rows, 1)) < 0.05:
                problem_type = "classification"
                score += 15.0
            else:
                problem_type = "regression"
                score += 20.0
        else:
            return 0.0, "unknown", "Unsupported column type for target"

        reason = f"Detected as {problem_type} target"
        if name_matched:
            reason += f" matching standard target keyword '{col_name}'"
        else:
            reason += f" with {unique_count} distinct values"

        return score, problem_type, reason
