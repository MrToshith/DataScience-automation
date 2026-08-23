import time
import pandas as pd
from typing import Dict, Any, Optional
from .agent_state import AgentState
from .tool_registry import ToolRegistry
from .report import ReportService
from ..utils.helpers import sanitize_for_json


class FastAutomationOrchestrator:
    @staticmethod
    def run(
        run_id: str,
        dataset_id: str,
        filename: str,
        df_raw: pd.DataFrame,
        user_target: Optional[str] = None,
        user_problem_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the direct, deterministic fast automation pipeline.
        Emits real event logs and persists stage artifacts.
        """
        state = AgentState(run_id=run_id, dataset_id=dataset_id, filename=filename, mode="fast", agent_model="None (Deterministic)")
        context: Dict[str, Any] = {
            "run_id": run_id,
            "dataset_id": dataset_id,
            "filename": filename,
            "df_raw": df_raw,
            "user_target": user_target,
            "user_problem_type": user_problem_type,
            "excluded_features": []
        }

        try:
            # 1. Understand the Data
            t0 = time.time()
            res_prof, finding = ToolRegistry.execute_tool("profile_dataset", {}, context)
            dt = time.time() - t0
            state.profile = res_prof["profile"]
            context["profile"] = state.profile
            state.log_event("TOOL_EXECUTION", "Understand", action="profile_dataset", tool_finding=finding, duration=dt)
            state.update_stage("understand", "Understand the Data", "Understanding the Dataset", finding, dt)

            # 2. Define the Goal
            t0 = time.time()
            res_task, finding = ToolRegistry.execute_tool("frame_task", {"target_column": user_target, "problem_type": user_problem_type}, context)
            dt = time.time() - t0
            state.task = res_task["task"]
            context["task"] = state.task
            state.log_event("TOOL_EXECUTION", "Frame", action="frame_task", tool_finding=finding, duration=dt)
            state.update_stage("frame", "Define the Goal", "Understanding the Prediction Task", finding, dt)

            # Preflight validation
            target = state.task["target_column"]
            if target not in df_raw.columns:
                raise ValueError(f"Target column '{target}' not found in dataset.")
            if df_raw[target].dropna().nunique() < 2:
                raise ValueError(f"Target column '{target}' must contain at least 2 distinct values.")

            # 3. Prepare the Dataset
            t0 = time.time()
            res_prep, finding = ToolRegistry.execute_tool("prepare_data", {}, context)
            dt = time.time() - t0
            state.cleaning = res_prep["cleaning"]
            context["df_clean"] = res_prep["df_clean"]
            context["train_df"] = res_prep["train_df"]
            context["test_df"] = res_prep["test_df"]
            state.log_event("TOOL_EXECUTION", "Prepare", action="prepare_data", tool_finding=finding, duration=dt)
            state.update_stage("prepare", "Prepare the Dataset", "Preparing the Data & Cleaning", finding, dt)

            # 4. Explore the Evidence
            t0 = time.time()
            res_eda, finding = ToolRegistry.execute_tool("explore_patterns", {}, context)
            dt = time.time() - t0
            state.eda = res_eda["eda"]
            context["eda"] = state.eda
            state.log_event("TOOL_EXECUTION", "Explore", action="explore_patterns", tool_finding=finding, duration=dt)
            state.update_stage("explore", "Explore the Evidence", "Exploring Patterns & Correlations", finding, dt)

            # 5. Improve the Features
            t0 = time.time()
            res_fe, finding = ToolRegistry.execute_tool("improve_features", {}, context)
            dt = time.time() - t0
            state.feature_engineering = res_fe["feature_engineering"]
            context["train_fe"] = res_fe["train_fe"]
            context["test_fe"] = res_fe["test_fe"]
            state.log_event("TOOL_EXECUTION", "Engineer", action="improve_features", tool_finding=finding, duration=dt)
            state.update_stage("engineer", "Improve the Features", "Improving the Features", finding, dt)

            # 6. Compare Models
            t0 = time.time()
            res_models, finding = ToolRegistry.execute_tool("train_models", {}, context)
            dt = time.time() - t0
            state.models = res_models["models"]
            context["models"] = state.models
            state.log_event("TOOL_EXECUTION", "Train", action="train_models", tool_finding=finding, duration=dt)
            state.update_stage("train", "Compare Models", "Training Candidate Models", finding, dt)

            # 7. Check Reliability
            t0 = time.time()
            res_leak, finding = ToolRegistry.execute_tool("audit_reliability", {}, context)
            dt = time.time() - t0
            state.leakage = res_leak["leakage"]
            context["leakage"] = state.leakage
            state.log_event("TOOL_EXECUTION", "Validate", action="audit_reliability", tool_finding=finding, duration=dt)
            state.update_stage("validate", "Check Reliability", "Checking for Leakage & Sanity", finding, dt)

            # 8. Explain the Result
            t0 = time.time()
            res_exp, finding = ToolRegistry.execute_tool("explain_winner", {}, context)
            dt = time.time() - t0
            state.explainability = res_exp["explainability"]
            context["explainability"] = state.explainability
            state.log_event("TOOL_EXECUTION", "Explain", action="explain_winner", tool_finding=finding, duration=dt)
            state.update_stage("explain", "Explain the Result", "Understanding the Winner", finding, dt)

            # 9. Summarize Findings
            t0 = time.time()
            context["run_data"] = state.to_dict()
            res_rep, finding = ToolRegistry.execute_tool("build_report", {}, context)
            dt = time.time() - t0
            state.report = res_rep["report"]
            state.log_event("STAGE_COMPLETE", "Report", action="build_report", tool_finding=finding, duration=dt)
            state.update_stage("report", "Summarize Findings", "Building the Final Report", finding, dt)

            state.finish(status="COMPLETED")
            return state.to_dict()

        except Exception as e:
            state.add_warning(f"Fast Automation failed: {str(e)}")
            state.finish(status="FAILED")
            raise e
