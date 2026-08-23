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
from .llm import llm_service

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


STAGE_DEFINITIONS = [
    {"id": "understand", "short_name": "Understand", "title": "Understanding the Dataset"},
    {"id": "frame", "short_name": "Frame", "title": "Understanding the Prediction Task"},
    {"id": "prepare", "short_name": "Prepare", "title": "Preparing the Data & Cleaning"},
    {"id": "explore", "short_name": "Explore", "title": "Exploring Patterns & Correlations"},
    {"id": "engineer", "short_name": "Engineer", "title": "Improving the Features"},
    {"id": "train", "short_name": "Train", "title": "Training Candidate Models"},
    {"id": "validate", "short_name": "Validate", "title": "Checking for Leakage & Sanity"},
    {"id": "explain", "short_name": "Explain", "title": "Understanding the Winner"},
    {"id": "report", "short_name": "Report", "title": "Building the Final Report"}
]


class PipelineOrchestrator:
    @staticmethod
    def run_pipeline(
        dataset_id: str,
        target_column: Optional[str] = None,
        problem_type: Optional[str] = None,
        run_mode: Optional[str] = "fast"
    ) -> Dict[str, Any]:
        mode = "agentic" if run_mode == "agentic" else "fast"
        run_id = f"run_{uuid.uuid4().hex[:10]}"
        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()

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

        if mode == "agentic":
            return PipelineOrchestrator._run_agentic_reasoning(
                run_id=run_id,
                dataset_id=dataset_id,
                filename=filename,
                df_raw=df_raw,
                user_target=target_column,
                user_problem_type=problem_type,
                created_at=created_at
            )
        else:
            return PipelineOrchestrator._run_fast_automation(
                run_id=run_id,
                dataset_id=dataset_id,
                filename=filename,
                df_raw=df_raw,
                user_target=target_column,
                user_problem_type=problem_type,
                created_at=created_at
            )

    @staticmethod
    def _run_fast_automation(
        run_id: str,
        dataset_id: str,
        filename: str,
        df_raw: pd.DataFrame,
        user_target: Optional[str],
        user_problem_type: Optional[str],
        created_at: str
    ) -> Dict[str, Any]:
        """Fast, deterministic automated data science pipeline."""
        start_total = time.time()
        stage_timings = {}
        pipeline_stages = []
        agent_timeline = []

        def log_event(stage_name: str, message: str, elapsed: float):
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            agent_timeline.append({
                "timestamp": ts,
                "stage": stage_name,
                "event": message,
                "duration_seconds": round(elapsed, 3)
            })

        # 1. Understand (Profiling)
        t0 = time.time()
        profile = ProfilerService.profile_dataframe(df_raw, dataset_id=dataset_id, filename=filename)
        dt_profile = time.time() - t0
        stage_timings["understand"] = round(dt_profile, 3)
        log_event("Understand", f"Inspected schema: {profile['num_rows']:,} rows, {profile['num_cols']} attributes.", dt_profile)
        pipeline_stages.append({
            "id": "understand", "name": "Understand", "title": "Understanding the Dataset",
            "status": "completed", "duration_seconds": round(dt_profile, 3),
            "summary": f"Detected {profile['num_rows']:,} rows, {profile['num_cols']} columns, and {profile['missing_cells_pct']}% missing data."
        })

        # 2. Frame (Target & Problem Identification)
        t0 = time.time()
        analysis_decision = analyst_agent.analyze(profile, user_target=user_target, user_problem_type=user_problem_type)
        target = analysis_decision["target_column"]
        p_type = analysis_decision["problem_type"]
        dt_frame = time.time() - t0
        stage_timings["frame"] = round(dt_frame, 3)
        log_event("Frame", f"Selected target '{target}' and framed task as {p_type}.", dt_frame)
        pipeline_stages.append({
            "id": "frame", "name": "Frame", "title": "Understanding the Prediction Task",
            "status": "completed", "duration_seconds": round(dt_frame, 3),
            "summary": f"Framed as {p_type} task targeting '{target}'."
        })

        if target not in df_raw.columns:
            raise ValueError(f"Target column '{target}' not found in dataset columns.")

        target_series = df_raw[target].dropna()
        if target_series.nunique() < 2:
            raise ValueError(f"Target column '{target}' contains only 1 unique class/value. At least 2 distinct values are required for machine learning.")

        # 3. Prepare (Cleaning, Imputation & Safe Holdout Split)
        t0 = time.time()
        cleaning_plan = cleaning_agent.plan(profile, target)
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
        stage_timings["prepare"] = round(dt_prepare, 3)
        dropped_count = len(cleaning_plan.get("dropped_columns", []))
        log_event("Prepare", f"Sanitized dataset: removed {profile['duplicate_rows_count']} duplicates, pruned {dropped_count} ID/constant columns, isolated 80/20 train-test splits.", dt_prepare)
        pipeline_stages.append({
            "id": "prepare", "name": "Prepare", "title": "Preparing the Data & Cleaning",
            "status": "completed", "duration_seconds": round(dt_prepare, 3),
            "summary": f"Cleaned {len(df_clean):,} records, pruned {dropped_count} non-predictive column(s), and established holdout test split."
        })

        # 4. Explore (EDA & Correlations)
        t0 = time.time()
        eda_data = eda_agent.run_eda(df_clean, target, p_type)
        dt_eda = time.time() - t0
        stage_timings["explore"] = round(dt_eda, 3)
        log_event("Explore", f"Generated target distributions, {len(eda_data.get('top_correlations', []))} correlation pairs, and statistical shapes.", dt_eda)
        pipeline_stages.append({
            "id": "explore", "name": "Explore", "title": "Exploring Patterns & Correlations",
            "status": "completed", "duration_seconds": round(dt_eda, 3),
            "summary": f"Computed correlation matrix across {len(eda_data.get('correlation_matrix', {}).get('columns', []))} numeric dimensions."
        })

        # 5. Engineer (Feature Engineering)
        t0 = time.time()
        train_fe, test_fe, fe_summary = feature_agent.engineer_features(train_df, test_df, target)
        dt_fe = time.time() - t0
        stage_timings["engineer"] = round(dt_fe, 3)
        log_event("Engineer", fe_summary.get("summary", "Examined feature skewness and collinearity."), dt_fe)
        pipeline_stages.append({
            "id": "engineer", "name": "Engineer", "title": "Improving the Features",
            "status": "completed", "duration_seconds": round(dt_fe, 3),
            "summary": fe_summary.get("summary", "Feature transformations evaluated.")
        })

        # 6. Train (Model Training & Benchmarking)
        t0 = time.time()
        model_results = model_agent.train_and_select(train_fe, test_fe, target, p_type, run_id)
        dt_train = time.time() - t0
        stage_timings["train"] = round(dt_train, 3)
        best_m_name = model_results.get("best_model", {}).get("model_name", "Model")
        best_metric_val = model_results.get("best_model", {}).get("metrics", {}).get("macro_f1" if p_type == "classification" else "rmse", 0)
        log_event("Train", f"Trained 4 candidate models + baseline. Winner: {best_m_name} ({'Macro F1' if p_type == 'classification' else 'RMSE'}: {best_metric_val}).", dt_train)
        pipeline_stages.append({
            "id": "train", "name": "Train", "title": "Training Candidate Models",
            "status": "completed", "duration_seconds": round(dt_train, 3),
            "summary": f"Benchmarked 4 algorithms. Champion: {best_m_name}."
        })

        # 7. Validate (Leakage & Sanity Audit)
        t0 = time.time()
        feature_importances = model_results.get("feature_importance", [])
        train_feature_names = [c for c in train_fe.columns if c != target]
        leakage_results = leakage_agent.audit(
            train_features=train_feature_names,
            target_column=target,
            problem_type=p_type,
            best_model=model_results.get("best_model", {}),
            feature_importance=feature_importances,
            train_df=train_fe
        )
        dt_leakage = time.time() - t0
        stage_timings["validate"] = round(dt_leakage, 3)
        log_event("Validate", f"Sanity Audit: {leakage_results.get('status')} ({leakage_results.get('headline')}).", dt_leakage)
        pipeline_stages.append({
            "id": "validate", "name": "Validate", "title": "Checking for Leakage & Sanity",
            "status": "completed", "duration_seconds": round(dt_leakage, 3),
            "summary": leakage_results.get("headline", "Leakage and sanity checks completed.")
        })

        # 8. Explain (Feature Explainability & Schema compilation)
        t0 = time.time()
        training_features_schema, training_stats = PipelineOrchestrator._build_prediction_schema(train_df, target)
        dt_explain = time.time() - t0
        stage_timings["explain"] = round(dt_explain, 3)
        log_event("Explain", f"Mapped feature importances across {len(training_features_schema)} predictive variables.", dt_explain)
        pipeline_stages.append({
            "id": "explain", "name": "Explain", "title": "Understanding the Winner",
            "status": "completed", "duration_seconds": round(dt_explain, 3),
            "summary": f"Identified top predictive factor: '{feature_importances[0]['feature'] if feature_importances else 'N/A'}'."
        })

        # 9. Report (Final Synthesis)
        t0 = time.time()
        run_data = {
            "run_id": run_id,
            "dataset_id": dataset_id,
            "run_mode": "fast",
            "agent_model": llm_service.default_model,
            "created_at": created_at,
            "status": "COMPLETED",
            "total_duration_seconds": round(time.time() - start_total, 3),
            "timings": stage_timings,
            "pipeline_stages": pipeline_stages,
            "agent_timeline": agent_timeline,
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
        report_data = report_agent.synthesize(run_data)
        dt_report = time.time() - t0
        stage_timings["report"] = round(dt_report, 3)
        log_event("Report", "Executive summary and strategic recommendations compiled.", dt_report)
        pipeline_stages.append({
            "id": "report", "name": "Report", "title": "Building the Final Report",
            "status": "completed", "duration_seconds": round(dt_report, 3),
            "summary": "Formal executive analysis synthesized."
        })

        run_data["timings"] = stage_timings
        run_data["total_duration_seconds"] = round(time.time() - start_total, 3)
        run_data["report"] = report_data
        run_data["pipeline_stages"] = pipeline_stages
        run_data["agent_timeline"] = agent_timeline

        # Persist master run
        PipelineOrchestrator._save_run_artifacts(run_id, dataset_id, run_data)
        return sanitize_for_json(run_data)

    @staticmethod
    def _run_agentic_reasoning(
        run_id: str,
        dataset_id: str,
        filename: str,
        df_raw: pd.DataFrame,
        user_target: Optional[str],
        user_problem_type: Optional[str],
        created_at: str
    ) -> Dict[str, Any]:
        """
        Agentic Reasoning Mode:
        A genuine iterative agent loop where Ollama (llama3.1:8b) observes structured facts,
        decides actions dynamically, observes results, and steers the data science workflow.
        """
        start_total = time.time()
        stage_timings = {}
        pipeline_stages = []
        agent_timeline = []
        decision_history = []

        def log_agent_decision(action: str, reason: str, goal: str, duration: float):
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            agent_timeline.append({
                "timestamp": ts,
                "action": action,
                "reason": reason,
                "goal": goal,
                "duration_seconds": round(duration, 3)
            })

        # Initialize internal agent workspace state
        state = {
            "dataset_id": dataset_id,
            "filename": filename,
            "df_raw": df_raw,
            "profile": None,
            "target": user_target,
            "problem_type": user_problem_type,
            "cleaning_plan": None,
            "df_clean": None,
            "train_df": None,
            "test_df": None,
            "train_fe": None,
            "test_fe": None,
            "fe_summary": None,
            "eda_data": None,
            "model_results": None,
            "leakage_results": None,
            "explainability": None,
            "report": None,
            "completed_stages": [],
            "observations": []
        }

        # Step 1: Mandatory baseline understanding
        t0 = time.time()
        state["profile"] = ProfilerService.profile_dataframe(df_raw, dataset_id=dataset_id, filename=filename)
        dt_prof = time.time() - t0
        stage_timings["understand"] = round(dt_prof, 3)
        state["completed_stages"].append("Understand")
        state["observations"].append(f"Dataset has {state['profile']['num_rows']:,} rows, {state['profile']['num_cols']} columns, {state['profile']['missing_cells_pct']}% nulls, and {state['profile']['duplicate_rows_count']} duplicates.")
        log_agent_decision("UNDERSTAND_DATASET", f"Inspected raw dataset schema and column distributions ({state['profile']['num_rows']:,} rows).", "Establish dataset foundation", dt_prof)
        pipeline_stages.append({
            "id": "understand", "name": "Understand", "title": "Understanding the Dataset",
            "status": "completed", "duration_seconds": round(dt_prof, 3),
            "summary": f"Detected {state['profile']['num_rows']:,} records and {state['profile']['num_cols']} attributes."
        })

        # Maximum agent reasoning budget
        max_agent_steps = 10
        step = 0

        while step < max_agent_steps:
            step += 1

            # Determine available valid actions based on current state
            available_actions = []
            if "Frame" not in state["completed_stages"]:
                available_actions.append("FRAME_PREDICTION_TASK")
            if "Prepare" not in state["completed_stages"] and "Frame" in state["completed_stages"]:
                available_actions.append("PREPARE_DATA")
            if "Explore" not in state["completed_stages"] and "Prepare" in state["completed_stages"]:
                available_actions.append("EXPLORE_PATTERNS")
            if "Engineer" not in state["completed_stages"] and "Prepare" in state["completed_stages"]:
                available_actions.append("IMPROVE_FEATURES")
            if "Train" not in state["completed_stages"] and "Prepare" in state["completed_stages"]:
                available_actions.append("BENCHMARK_MODELS")
            if "Validate" not in state["completed_stages"] and "Train" in state["completed_stages"]:
                available_actions.append("AUDIT_LEAKAGE")
            if "Explain" not in state["completed_stages"] and "Train" in state["completed_stages"]:
                available_actions.append("UNDERSTAND_WINNER")
            if "Report" not in state["completed_stages"] and "Validate" in state["completed_stages"] and "Train" in state["completed_stages"]:
                available_actions.append("BUILD_REPORT")
            
            if not available_actions:
                available_actions.append("FINISH")

            # Build compact structured state summary for llama3.1:8b
            state_summary = {
                "rows": state["profile"]["num_rows"],
                "columns": state["profile"]["num_cols"],
                "target": state.get("target"),
                "problem_type": state.get("problem_type"),
                "missing_pct": state["profile"]["missing_cells_pct"],
                "duplicates": state["profile"]["duplicate_rows_count"],
                "completed_stages": state["completed_stages"],
                "observations": state["observations"][-4:],
                "latest_model_summary": {
                    "champion": state["model_results"]["best_model"]["model_name"] if state.get("model_results") else None,
                    "metrics": state["model_results"]["best_model"]["metrics"] if state.get("model_results") else None
                } if state.get("model_results") else None
            }

            # Consult LLM decision engine
            t_decision_start = time.time()
            decision = llm_service.decide_agentic_action(state_summary, available_actions, decision_history)
            dt_decision = time.time() - t_decision_start

            action = decision.get("action", "FINISH")
            reason = decision.get("reason", "Agent chosen action.")
            goal = decision.get("next_goal", "Advance workflow.")

            decision_history.append(decision)
            log_agent_decision(action, reason, goal, dt_decision)

            # Execute decided action in Python
            t_exec_start = time.time()

            if action == "FRAME_PREDICTION_TASK":
                analysis_decision = analyst_agent.analyze(state["profile"], user_target=user_target, user_problem_type=user_problem_type)
                state["target"] = analysis_decision["target_column"]
                state["problem_type"] = analysis_decision["problem_type"]
                state["analysis_decision"] = analysis_decision
                state["completed_stages"].append("Frame")
                state["observations"].append(f"Target identified as '{state['target']}' ({state['problem_type']}).")
                dt_exec = time.time() - t_exec_start
                stage_timings["frame"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "frame", "name": "Frame", "title": "Understanding the Prediction Task",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": f"Framed as {state['problem_type']} task targeting '{state['target']}'."
                })

            elif action == "PREPARE_DATA":
                target = state["target"]
                cleaning_plan = cleaning_agent.plan(state["profile"], target)
                df_clean = CleanerService.apply_initial_cleaning(state["df_raw"], cleaning_plan)
                df_clean = df_clean.dropna(subset=[target]).reset_index(drop=True)

                y = df_clean[target]
                can_stratify = False
                if state["problem_type"] == "classification":
                    val_counts = y.value_counts()
                    if (val_counts >= 2).all() and len(val_counts) < len(y) * 0.5:
                        can_stratify = True

                train_df, test_df = train_test_split(
                    df_clean, test_size=0.20, random_state=42, stratify=y if can_stratify else None
                )
                state["cleaning_plan"] = cleaning_plan
                state["df_clean"] = df_clean
                state["train_df"] = train_df.reset_index(drop=True)
                state["test_df"] = test_df.reset_index(drop=True)
                state["train_fe"] = state["train_df"].copy()
                state["test_fe"] = state["test_df"].copy()
                state["completed_stages"].append("Prepare")
                dropped_num = len(cleaning_plan.get("dropped_columns", []))
                state["observations"].append(f"Prepared {len(df_clean):,} records, pruned {dropped_num} ID columns, established 80/20 holdout splits.")
                dt_exec = time.time() - t_exec_start
                stage_timings["prepare"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "prepare", "name": "Prepare", "title": "Preparing the Data & Cleaning",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": f"Sanitized data, pruned {dropped_num} non-predictive column(s), and established holdout test split."
                })

            elif action == "EXPLORE_PATTERNS":
                eda_data = eda_agent.run_eda(state["df_clean"], state["target"], state["problem_type"])
                state["eda_data"] = eda_data
                state["completed_stages"].append("Explore")
                state["observations"].append(f"EDA computed: {len(eda_data.get('top_correlations', []))} top correlation pairs and distribution shapes.")
                dt_exec = time.time() - t_exec_start
                stage_timings["explore"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "explore", "name": "Explore", "title": "Exploring Patterns & Correlations",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": f"Computed correlation matrices and feature-vs-target patterns."
                })

            elif action == "IMPROVE_FEATURES":
                train_fe, test_fe, fe_summary = feature_agent.engineer_features(state["train_df"], state["test_df"], state["target"])
                state["train_fe"] = train_fe
                state["test_fe"] = test_fe
                state["fe_summary"] = fe_summary
                state["completed_stages"].append("Engineer")
                state["observations"].append(fe_summary.get("summary", "Feature transformations evaluated."))
                dt_exec = time.time() - t_exec_start
                stage_timings["engineer"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "engineer", "name": "Engineer", "title": "Improving the Features",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": fe_summary.get("summary", "Feature transformations evaluated.")
                })

            elif action == "BENCHMARK_MODELS":
                if state["fe_summary"] is None:
                    # If feature engineering not yet run, run it now
                    train_fe, test_fe, fe_summary = feature_agent.engineer_features(state["train_df"], state["test_df"], state["target"])
                    state["train_fe"] = train_fe
                    state["test_fe"] = test_fe
                    state["fe_summary"] = fe_summary
                    state["completed_stages"].append("Engineer")

                model_results = model_agent.train_and_select(state["train_fe"], state["test_fe"], state["target"], state["problem_type"], run_id)
                state["model_results"] = model_results
                state["completed_stages"].append("Train")
                best_m = model_results.get("best_model", {})
                score_str = f"Macro F1: {best_m.get('metrics', {}).get('macro_f1')}" if state["problem_type"] == "classification" else f"RMSE: {best_m.get('metrics', {}).get('rmse')}"
                state["observations"].append(f"Trained 4 algorithms + baseline. Best: {best_m.get('model_name')} ({score_str}).")
                
                # Check for suspicious score
                acc = best_m.get("metrics", {}).get("accuracy", 0)
                if acc >= 0.999:
                    state["observations"].append("Agent detected near-perfect model accuracy (100%). Requesting mandatory leakage audit.")

                dt_exec = time.time() - t_exec_start
                stage_timings["train"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "train", "name": "Train", "title": "Training Candidate Models",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": f"Benchmarked 4 algorithms. Champion: {best_m.get('model_name')}."
                })

            elif action == "AUDIT_LEAKAGE":
                feature_importances = state["model_results"].get("feature_importance", [])
                train_feature_names = [c for c in state["train_fe"].columns if c != state["target"]]
                leakage_results = leakage_agent.audit(
                    train_features=train_feature_names,
                    target_column=state["target"],
                    problem_type=state["problem_type"],
                    best_model=state["model_results"].get("best_model", {}),
                    feature_importance=feature_importances,
                    train_df=state["train_fe"]
                )
                state["leakage_results"] = leakage_results
                state["completed_stages"].append("Validate")
                state["observations"].append(f"Leakage Audit Status: {leakage_results.get('status')} - {leakage_results.get('headline')}.")
                dt_exec = time.time() - t_exec_start
                stage_timings["validate"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "validate", "name": "Validate", "title": "Checking for Leakage & Sanity",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": leakage_results.get("headline", "Leakage checks completed.")
                })

            elif action == "UNDERSTAND_WINNER":
                training_features_schema, training_stats = PipelineOrchestrator._build_prediction_schema(state["train_df"], state["target"])
                state["explainability"] = {
                    "top_features": state["model_results"].get("feature_importance", []),
                    "training_features_schema": training_features_schema,
                    "training_stats": training_stats
                }
                state["completed_stages"].append("Explain")
                state["observations"].append("Feature attribution and live prediction schema synthesized.")
                dt_exec = time.time() - t_exec_start
                stage_timings["explain"] = round(dt_exec, 3)
                pipeline_stages.append({
                    "id": "explain", "name": "Explain", "title": "Understanding the Winner",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": f"Top predictive feature: '{state['explainability']['top_features'][0]['feature'] if state['explainability']['top_features'] else 'N/A'}'."
                })

            elif action in ["BUILD_REPORT", "FINISH"]:
                # Ensure all intermediate artifacts exist before synthesizing
                if state["eda_data"] is None and state.get("df_clean") is not None:
                    state["eda_data"] = eda_agent.run_eda(state["df_clean"], state["target"], state["problem_type"])
                if state["explainability"] is None and state.get("train_df") is not None:
                    training_features_schema, training_stats = PipelineOrchestrator._build_prediction_schema(state["train_df"], state["target"])
                    state["explainability"] = {
                        "top_features": state["model_results"].get("feature_importance", []) if state.get("model_results") else [],
                        "training_features_schema": training_features_schema,
                        "training_stats": training_stats
                    }

                run_data = {
                    "run_id": run_id,
                    "dataset_id": dataset_id,
                    "run_mode": "agentic",
                    "agent_model": llm_service.default_model,
                    "created_at": created_at,
                    "status": "COMPLETED",
                    "total_duration_seconds": round(time.time() - start_total, 3),
                    "timings": stage_timings,
                    "pipeline_stages": pipeline_stages,
                    "agent_timeline": agent_timeline,
                    "dataset": {
                        "dataset_id": dataset_id,
                        "filename": filename,
                        "num_rows": state["profile"].get("num_rows"),
                        "num_cols": state["profile"].get("num_cols"),
                        "missing_cells_pct": state["profile"].get("missing_cells_pct"),
                        "total_missing_cells": state["profile"].get("total_missing_cells"),
                        "duplicate_rows_count": state["profile"].get("duplicate_rows_count"),
                        "duplicate_rows_pct": state["profile"].get("duplicate_rows_pct"),
                        "columns": state["profile"].get("columns", []),
                        "sample_data": state["profile"].get("sample_data", [])
                    },
                    "analysis": {
                        "target_column": state["target"],
                        "problem_type": state["problem_type"],
                        "explanation": state.get("analysis_decision", {}).get("explanation", ""),
                        "target_candidates": state["profile"].get("target_candidates", [])
                    },
                    "cleaning": state.get("cleaning_plan", {}),
                    "eda": state.get("eda_data", {}),
                    "feature_engineering": state.get("fe_summary", {}),
                    "models": state.get("model_results", {}),
                    "leakage": state.get("leakage_results", {}),
                    "explainability": state.get("explainability", {})
                }
                report_data = report_agent.synthesize(run_data)
                dt_exec = time.time() - t_exec_start
                stage_timings["report"] = round(dt_exec, 3)
                state["completed_stages"].append("Report")
                pipeline_stages.append({
                    "id": "report", "name": "Report", "title": "Building the Final Report",
                    "status": "completed", "duration_seconds": round(dt_exec, 3),
                    "summary": "Formal executive analysis synthesized by AI agent."
                })

                run_data["timings"] = stage_timings
                run_data["total_duration_seconds"] = round(time.time() - start_total, 3)
                run_data["report"] = report_data
                run_data["pipeline_stages"] = pipeline_stages
                run_data["agent_timeline"] = agent_timeline

                PipelineOrchestrator._save_run_artifacts(run_id, dataset_id, run_data)
                return sanitize_for_json(run_data)

        # Fallback if loop ended
        return PipelineOrchestrator.get_run(run_id) or PipelineOrchestrator._run_fast_automation(
            run_id, dataset_id, filename, df_raw, user_target, user_problem_type, created_at
        )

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
    def _save_run_artifacts(run_id: str, dataset_id: str, run_data: Dict[str, Any]) -> None:
        run_file = RUNS_DIR / f"{run_id}.json"
        save_json(run_file, run_data)
        dataset_latest = RUNS_DIR / f"latest_{dataset_id}.json"
        save_json(dataset_latest, run_data)

    @staticmethod
    def get_run(run_id: str) -> Optional[Dict[str, Any]]:
        run_file = RUNS_DIR / f"{run_id}.json"
        if not run_file.exists():
            return None
        return load_json(run_file)
