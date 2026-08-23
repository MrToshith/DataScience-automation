import time
import uuid
import datetime
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from sklearn.model_selection import train_test_split

from .profiler import ProfilerService
from .cleaner import CleanerService
from .eda import EDAService
from .feature_engineering import FeatureEngineeringService
from .modeling import ModelingService
from .leakage import LeakageCheckerService
from .explainability import ExplainabilityService
from .report import ReportService

from ..utils.helpers import (
    sanitize_for_json, save_json, load_json,
    DATASETS_DIR, SAMPLES_DIR, RUNS_DIR
)


class PipelineOrchestrator:
    @staticmethod
    def run_pipeline(
        dataset_id: str,
        target_column: Optional[str] = None,
        problem_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the end-to-end deterministic automated data science pipeline:
        Understand -> Define Goal -> Prepare -> Explore -> Improve Features -> Compare Models -> Check Reliability -> Explain -> Report
        """
        start_total = time.time()
        run_id = f"run_{uuid.uuid4().hex[:10]}"
        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        pipeline_stages: List[Dict[str, Any]] = []

        # Locate dataset
        csv_path = DATASETS_DIR / f"{dataset_id}.csv"
        if not csv_path.exists():
            csv_path = SAMPLES_DIR / f"{dataset_id}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"Dataset '{dataset_id}' not found in storage.")

        filename = csv_path.name
        try:
            df_raw = pd.read_csv(csv_path)
        except UnicodeDecodeError:
            df_raw = pd.read_csv(csv_path, encoding="latin1")

        if df_raw.empty:
            raise ValueError("Uploaded dataset is completely empty.")
        if df_raw.shape[0] < 10:
            raise ValueError(f"Dataset has only {df_raw.shape[0]} rows. Supervised ML requires at least 10 rows.")

        # Stage 1: Understanding the data (Profiling)
        t0 = time.time()
        profile = ProfilerService.profile_dataframe(df_raw, dataset_id=dataset_id, filename=filename)
        dt_profile = time.time() - t0
        pipeline_stages.append({
            "id": "understand",
            "name": "Understanding the data",
            "status": "completed",
            "duration_seconds": round(dt_profile, 3),
            "summary": f"Detected {profile['num_rows']:,} rows, {profile['num_cols']} columns, and {profile['missing_cells_pct']}% missing data."
        })

        # Stage 2: Defining the goal (Target & Task Identification)
        t0 = time.time()
        target = target_column or profile.get("detected_target") or df_raw.columns[-1]
        p_type = problem_type or profile.get("detected_problem_type") or "classification"

        if target not in df_raw.columns:
            raise ValueError(f"Target column '{target}' not found in dataset columns.")

        target_series = df_raw[target].dropna()
        if target_series.nunique() < 2:
            raise ValueError(f"Target column '{target}' contains only 1 unique value. At least 2 distinct values are required for machine learning.")

        dt_frame = time.time() - t0
        pipeline_stages.append({
            "id": "frame",
            "name": "Defining the goal",
            "status": "completed",
            "duration_seconds": round(dt_frame, 3),
            "summary": f"Framed as {p_type} task targeting '{target}'."
        })

        # Stage 3: Preparing the dataset (Cleaning, Imputation & Holdout Split)
        t0 = time.time()
        cleaning_plan = CleanerService.plan_cleaning(profile, target)
        df_clean = CleanerService.apply_initial_cleaning(df_raw, cleaning_plan)
        df_clean = df_clean.dropna(subset=[target]).reset_index(drop=True)

        y = df_clean[target]
        can_stratify = False
        if p_type == "classification":
            val_counts = y.value_counts()
            if (val_counts >= 2).all() and len(val_counts) < len(y) * 0.5:
                can_stratify = True

        train_df, test_df = train_test_split(
            df_clean, test_size=0.20, random_state=42, stratify=y if can_stratify else None
        )
        train_df = train_df.reset_index(drop=True)
        test_df = test_df.reset_index(drop=True)
        dt_prepare = time.time() - t0
        dropped_count = len(cleaning_plan.get("dropped_columns", []))
        pipeline_stages.append({
            "id": "prepare",
            "name": "Preparing the dataset",
            "status": "completed",
            "duration_seconds": round(dt_prepare, 3),
            "summary": f"Sanitized {len(df_clean):,} records, pruned {dropped_count} non-predictive column(s), and established holdout test split (Train: {len(train_df):,}, Test: {len(test_df):,})."
        })

        # Stage 4: Exploring patterns (EDA)
        t0 = time.time()
        eda_data = EDAService.generate_eda(df_clean, target, p_type)
        dt_eda = time.time() - t0
        pipeline_stages.append({
            "id": "explore",
            "name": "Exploring patterns",
            "status": "completed",
            "duration_seconds": round(dt_eda, 3),
            "summary": f"Computed correlation matrices and distribution shapes across {len(eda_data.get('correlation_matrix', {}).get('columns', []))} dimensions."
        })

        # Stage 5: Improving features (Feature Engineering - fitted strictly on train_df)
        t0 = time.time()
        train_fe, test_fe, fe_summary = FeatureEngineeringService.apply_feature_engineering(train_df, test_df, target)
        dt_fe = time.time() - t0
        pipeline_stages.append({
            "id": "engineer",
            "name": "Improving features",
            "status": "completed",
            "duration_seconds": round(dt_fe, 3),
            "summary": fe_summary.get("summary", "Feature transformations evaluated and fitted.")
        })

        # Stage 6: Comparing models (Benchmarking on holdout splits)
        t0 = time.time()
        model_results = ModelingService.train_and_evaluate(train_fe, test_fe, target, p_type, run_id)
        dt_train = time.time() - t0
        best_m = model_results.get("best_model", {})
        metric_val = best_m.get("metrics", {}).get("macro_f1" if p_type == "classification" else "rmse", 0)
        pipeline_stages.append({
            "id": "train",
            "name": "Comparing models",
            "status": "completed",
            "duration_seconds": round(dt_train, 3),
            "summary": f"Benchmarked 4 algorithms + baseline. Winner: {best_m.get('model_name')} ({'Macro F1' if p_type == 'classification' else 'RMSE'}: {metric_val})."
        })

        # Stage 7: Checking reliability (Leakage & Sanity Audit)
        t0 = time.time()
        feature_importances = model_results.get("feature_importance", [])
        train_feature_names = [c for c in train_fe.columns if c != target]
        leakage_results = LeakageCheckerService.inspect_leakage(
            train_features=train_feature_names,
            target_column=target,
            problem_type=p_type,
            best_model=best_m,
            feature_importance=feature_importances,
            train_df=train_fe,
            test_df=test_fe
        )
        dt_leakage = time.time() - t0
        pipeline_stages.append({
            "id": "validate",
            "name": "Checking reliability",
            "status": "completed",
            "duration_seconds": round(dt_leakage, 3),
            "summary": leakage_results.get("headline", "Validation audit completed.")
        })

        # Stage 8: Explaining the result (Prediction Schema & Feature Weights)
        t0 = time.time()
        training_features_schema, training_stats = PipelineOrchestrator._build_prediction_schema(train_df, target)
        dt_explain = time.time() - t0
        top_feat_name = feature_importances[0]["feature"] if feature_importances else "N/A"
        pipeline_stages.append({
            "id": "explain",
            "name": "Explaining the result",
            "status": "completed",
            "duration_seconds": round(dt_explain, 3),
            "summary": f"Top predictive factor: '{top_feat_name}'."
        })

        # Assemble full run payload
        total_duration = round(time.time() - start_total, 3)
        run_data = {
            "run_id": run_id,
            "dataset_id": dataset_id,
            "created_at": created_at,
            "status": "COMPLETED",
            "total_duration_seconds": total_duration,
            "pipeline_stages": pipeline_stages,
            "dataset": {
                "dataset_id": dataset_id,
                "filename": filename,
                "num_rows": profile.get("num_rows"),
                "num_cols": profile.get("num_cols"),
                "missing_cells_pct": profile.get("missing_cells_pct"),
                "total_missing_cells": profile.get("total_missing_cells"),
                "duplicate_rows_count": profile.get("duplicate_rows_count"),
                "duplicate_rows_pct": profile.get("duplicate_rows_pct"),
                "columns": profile.get("columns", []),
                "sample_data": profile.get("sample_data", [])
            },
            "analysis": {
                "target_column": target,
                "problem_type": p_type,
                "explanation": f"Framed as {p_type} task targeting '{target}'."
            },
            "cleaning": cleaning_plan,
            "eda": eda_data,
            "feature_engineering": fe_summary,
            "models": model_results,
            "leakage": leakage_results,
            "explainability": {
                "top_features": feature_importances,
                "training_features_schema": training_features_schema,
                "training_stats": training_stats
            }
        }

        # Stage 9: Preparing your report (Final Synthesis)
        t0 = time.time()
        report_data = ReportService.generate_report(run_data)
        dt_report = time.time() - t0
        pipeline_stages.append({
            "id": "report",
            "name": "Preparing your report",
            "status": "completed",
            "duration_seconds": round(dt_report, 3),
            "summary": "Executive analysis and strategic recommendations synthesized."
        })
        run_data["report"] = report_data
        run_data["pipeline_stages"] = pipeline_stages

        # Save artifacts
        run_file = RUNS_DIR / f"{run_id}.json"
        save_json(run_file, run_data)
        dataset_latest = RUNS_DIR / f"latest_{dataset_id}.json"
        save_json(dataset_latest, run_data)

        return sanitize_for_json(run_data)

    @staticmethod
    def _build_prediction_schema(train_df: pd.DataFrame, target: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        training_features_schema = []
        training_stats = {}
        for col in train_df.columns:
            if col == target:
                continue
            series = train_df[col].dropna()
            is_num = pd.api.types.is_numeric_dtype(series)
            if is_num:
                min_v = float(series.min()) if len(series) > 0 else 0.0
                max_v = float(series.max()) if len(series) > 0 else 100.0
                mean_v = float(series.mean()) if len(series) > 0 else 50.0
                std_v = float(series.std()) if len(series) > 1 else 1.0
                step_v = 1 if series.dtype in [np.int64, int] else round((max_v - min_v) / 100.0, 2) or 0.1

                training_stats[col] = {"mean": mean_v, "std": std_v, "min": min_v, "max": max_v}
                training_features_schema.append({
                    "name": col,
                    "type": "numeric",
                    "min": min_v,
                    "max": max_v,
                    "default": round(mean_v, 2),
                    "step": max(step_v, 0.01)
                })
            else:
                top_cats = [str(x) for x in series.unique() if pd.notna(x)][:20]
                default_cat = str(series.mode().iloc[0]) if len(series) > 0 else (top_cats[0] if top_cats else "Standard")
                training_stats[col] = {"categories": top_cats, "mode": default_cat}
                training_features_schema.append({
                    "name": col,
                    "type": "categorical",
                    "options": top_cats,
                    "default": default_cat
                })
        return training_features_schema, training_stats

    @staticmethod
    def get_run(run_id: str) -> Optional[Dict[str, Any]]:
        run_file = RUNS_DIR / f"{run_id}.json"
        if not run_file.exists():
            return None
        return load_json(run_file)
