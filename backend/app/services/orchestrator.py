import uuid
import datetime
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from pathlib import Path
from sklearn.model_selection import train_test_split

from .profiler import ProfilerService
from .cleaner import CleanerService
from ..agents.analyst_agent import analyst_agent
from ..agents.cleaning_agent import cleaning_agent
from ..agents.eda_agent import eda_agent
from ..agents.feature_agent import feature_agent
from ..agents.model_agent import model_agent
from ..agents.leakage_agent import leakage_agent
from ..agents.report_agent import report_agent

from ..utils.helpers import (
    sanitize_for_json, save_json, load_json,
    DATASETS_DIR, SAMPLES_DIR, RUNS_DIR
)


class PipelineOrchestrator:
    @staticmethod
    def run_pipeline(dataset_id: str, target_column: Optional[str] = None, problem_type: Optional[str] = None) -> Dict[str, Any]:
        run_id = f"run_{uuid.uuid4().hex[:10]}"
        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()

        # Locate dataset
        csv_path = DATASETS_DIR / f"{dataset_id}.csv"
        if not csv_path.exists():
            csv_path = SAMPLES_DIR / f"{dataset_id}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"Dataset '{dataset_id}' not found in storage.")

        filename = csv_path.name
        # Try loading CSV with fallback encodings
        try:
            df_raw = pd.read_csv(csv_path)
        except UnicodeDecodeError:
            df_raw = pd.read_csv(csv_path, encoding="latin1")

        if df_raw.empty:
            raise ValueError("Uploaded dataset is completely empty.")

        if df_raw.shape[0] < 10:
            raise ValueError(f"Dataset has only {df_raw.shape[0]} rows. Supervised ML requires at least 10 rows.")

        # Stage 1: Profiling
        profile = ProfilerService.profile_dataframe(df_raw, dataset_id=dataset_id, filename=filename)

        # Stage 2: Analyst Agent (Target & Problem Type)
        analysis_decision = analyst_agent.analyze(profile, user_target=target_column, user_problem_type=problem_type)
        target = analysis_decision["target_column"]
        p_type = analysis_decision["problem_type"]

        if target not in df_raw.columns:
            raise ValueError(f"Target column '{target}' not found in dataset columns.")

        # Check target validity
        target_series = df_raw[target].dropna()
        if target_series.nunique() < 2:
            raise ValueError(f"Target column '{target}' contains only 1 unique class/value. At least 2 distinct values are required for machine learning.")

        # Stage 3: Cleaning Agent
        cleaning_plan = cleaning_agent.plan(profile, target)
        df_clean = CleanerService.apply_initial_cleaning(df_raw, cleaning_plan)

        # Ensure target rows without nulls for ML
        df_clean = df_clean.dropna(subset=[target]).reset_index(drop=True)

        # Stage 4: Train / Test Split (Safe isolation)
        y = df_clean[target]
        can_stratify = False
        if p_type == "classification":
            val_counts = y.value_counts()
            if (val_counts >= 2).all() and len(val_counts) < len(y) * 0.5:
                can_stratify = True

        train_df, test_df = train_test_split(
            df_clean,
            test_size=0.20,
            random_state=42,
            stratify=y if can_stratify else None
        )
        train_df = train_df.reset_index(drop=True)
        test_df = test_df.reset_index(drop=True)

        # Stage 5: EDA Agent (computed on full cleaned dataset for comprehensive visualization)
        eda_data = eda_agent.run_eda(df_clean, target, p_type)

        # Stage 6: Feature Engineering Agent (Fitted strictly on train_df)
        train_fe, test_fe, fe_summary = feature_agent.engineer_features(train_df, test_df, target)

        # Stage 7: Model Training & Evaluation Agent
        model_results = model_agent.train_and_select(train_fe, test_fe, target, p_type, run_id)

        # Stage 8: Explainability & Feature Importances
        feature_importances = model_results.get("feature_importance", [])
        train_feature_names = [c for c in train_fe.columns if c != target]

        # Stage 9: Leakage & Sanity Check Agent
        leakage_results = leakage_agent.audit(
            train_features=train_feature_names,
            target_column=target,
            problem_type=p_type,
            best_model=model_results.get("best_model", {}),
            feature_importance=feature_importances,
            train_df=train_fe
        )

        # Compile Feature Schema & Statistics for Interactive Prediction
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

        # Assemble Full Run State
        run_data = {
            "run_id": run_id,
            "dataset_id": dataset_id,
            "created_at": created_at,
            "status": "COMPLETED",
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
                "explanation": analysis_decision.get("explanation", ""),
                "target_candidates": profile.get("target_candidates", [])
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

        # Stage 10: Report Agent (Final Synthesis)
        report_data = report_agent.synthesize(run_data)
        run_data["report"] = report_data

        # Persist single source of truth
        run_file = RUNS_DIR / f"{run_id}.json"
        save_json(run_file, run_data)

        # Also link latest run to dataset_id
        dataset_latest = RUNS_DIR / f"latest_{dataset_id}.json"
        save_json(dataset_latest, run_data)

        return sanitize_for_json(run_data)

    @staticmethod
    def get_run(run_id: str) -> Optional[Dict[str, Any]]:
        run_file = RUNS_DIR / f"{run_id}.json"
        if not run_file.exists():
            return None
        return load_json(run_file)
