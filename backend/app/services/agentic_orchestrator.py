import time
import pandas as pd
from typing import Dict, Any, Optional, List
from .agent_state import AgentState
from .tool_registry import ToolRegistry
from .llm import llm_service


class AgenticOrchestrator:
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
        Executes a genuine Agentic Reasoning loop powered by llama3.1:8b.
        The AI agent dynamically decides actions, observes findings, investigates anomalies, and creates deliverables.
        """
        # Gating: Check exact model readiness
        health = llm_service.check_health()
        if not health["ollama_online"]:
            raise RuntimeError("Agentic Reasoning mode requires Ollama running locally at http://localhost:11434. Please start Ollama or switch to Fast Automation.")
        if not health["agentic_ready"]:
            raise RuntimeError(f"Agentic Reasoning mode requires the exact model '{llm_service.default_model}'. Installed models: {health['installed_models']}. Run 'ollama run {llm_service.default_model}' to install.")

        state = AgentState(run_id=run_id, dataset_id=dataset_id, filename=filename, mode="agentic", agent_model=llm_service.default_model)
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
            # 1. Mandatory Step: Profile Dataset
            t0 = time.time()
            res_prof, finding = ToolRegistry.execute_tool("profile_dataset", {}, context)
            dt = time.time() - t0
            state.profile = res_prof["profile"]
            context["profile"] = state.profile
            state.completed_actions.append("profile_dataset")
            state.add_observation(finding)
            state.log_event("TOOL_EXECUTION", "Understand the Data", action="profile_dataset", tool_finding=finding, duration=dt)
            state.update_stage("understand", "Understand the Data", "Understanding the Dataset", finding, dt)

            # Max agent reasoning budget
            max_iterations = 12
            iteration = 0

            while iteration < max_iterations:
                iteration += 1

                # Determine currently valid allowed actions based on state
                allowed_actions = AgenticOrchestrator._get_allowed_actions(state)

                # Prepare structured state facts for llama3.1:8b
                latest_model_info = {}
                if state.models.get("best_model"):
                    bm = state.models["best_model"]
                    p_type = state.task.get("problem_type", "classification")
                    latest_model_info = {
                        "winning_model": bm.get("model_name"),
                        "metrics": bm.get("metrics"),
                        "primary_score": bm.get("metrics", {}).get("macro_f1" if p_type == "classification" else "rmse")
                    }

                state_summary = {
                    "rows": state.profile.get("num_rows"),
                    "columns": state.profile.get("num_cols"),
                    "target": state.task.get("target_column"),
                    "problem_type": state.task.get("problem_type"),
                    "completed_actions": state.completed_actions,
                    "observations": state.observations[-4:],
                    "warnings": state.warnings[-3:],
                    "latest_model_summary": latest_model_info
                }

                # Query llama3.1:8b for structured action decision
                t_decision = time.time()
                decision = llm_service.decide_agentic_action(state_summary, allowed_actions, state.decision_history)
                dt_decision = time.time() - t_decision

                if not decision:
                    # Fallback to next logical allowed action if LLM times out or errors
                    chosen_action = allowed_actions[0]
                    decision = {
                        "action": chosen_action,
                        "arguments": {},
                        "objective": "Advance pipeline safely after LLM retry limit",
                        "user_summary": f"Selected {chosen_action} to progress workflow.",
                        "confidence": 0.70
                    }

                action_name = decision["action"]
                state.decision_history.append(decision)

                # Log Agent Decision
                state.log_event(
                    "DECISION",
                    AgenticOrchestrator._get_stage_name_for_action(action_name),
                    action=action_name,
                    decision_summary=decision["user_summary"],
                    objective=decision["objective"],
                    duration=dt_decision
                )

                # Execute Action in Python
                t_tool = time.time()
                tool_res, tool_finding = ToolRegistry.execute_tool(action_name, decision.get("arguments", {}), context)
                dt_tool = time.time() - t_tool

                state.completed_actions.append(action_name)
                state.add_observation(tool_finding)

                # Apply tool results to state and context
                if "task" in tool_res:
                    state.task = tool_res["task"]
                    context["task"] = state.task
                    state.update_stage("frame", "Define the Goal", "Understanding the Prediction Task", tool_finding, dt_tool)
                if "cleaning" in tool_res:
                    state.cleaning = tool_res["cleaning"]
                    context["df_clean"] = tool_res["df_clean"]
                    context["train_df"] = tool_res["train_df"]
                    context["test_df"] = tool_res["test_df"]
                    state.update_stage("prepare", "Prepare the Dataset", "Preparing the Data & Cleaning", tool_finding, dt_tool)
                if "eda" in tool_res:
                    state.eda = tool_res["eda"]
                    context["eda"] = state.eda
                    state.update_stage("explore", "Explore the Evidence", "Exploring Patterns & Correlations", tool_finding, dt_tool)
                if "feature_engineering" in tool_res:
                    state.feature_engineering = tool_res["feature_engineering"]
                    context["train_fe"] = tool_res["train_fe"]
                    context["test_fe"] = tool_res["test_fe"]
                    state.update_stage("engineer", "Improve the Features", "Improving the Features", tool_finding, dt_tool)
                if "models" in tool_res:
                    state.models = tool_res["models"]
                    context["models"] = state.models
                    state.update_stage("train", "Compare Models", "Training Candidate Models", tool_finding, dt_tool)
                if "leakage" in tool_res:
                    state.leakage = tool_res["leakage"]
                    context["leakage"] = state.leakage
                    state.update_stage("validate", "Check Reliability", "Checking for Leakage & Sanity", tool_finding, dt_tool)
                    if state.leakage.get("status") in ["WARNING", "HIGH_RISK"]:
                        state.add_warning(state.leakage.get("headline") + ": " + state.leakage.get("reason"))
                if "excluded_features" in tool_res:
                    context["excluded_features"] = tool_res["excluded_features"]
                    state.ablation_history = tool_res.get("ablation_history")
                    state.add_observation(f"Ablated suspicious feature: {tool_res.get('ablation_history', {}).get('ablated_feature')}")
                if "explainability" in tool_res:
                    state.explainability = tool_res["explainability"]
                    context["explainability"] = state.explainability
                    state.update_stage("explain", "Explain the Result", "Understanding the Winner", tool_finding, dt_tool)
                if "report" in tool_res:
                    state.report = tool_res["report"]
                    state.update_stage("report", "Summarize Findings", "Building the Final Report", tool_finding, dt_tool)

                # Log Tool Finding
                state.log_event(
                    "TOOL_EXECUTION",
                    AgenticOrchestrator._get_stage_name_for_action(action_name),
                    action=action_name,
                    tool_finding=tool_finding,
                    duration=dt_tool
                )

                # Check if finished
                if action_name == "finish" or (state.report and "audit_reliability" in state.completed_actions):
                    break

            # Guarantee required artifacts exist before concluding
            if not state.report:
                context["run_data"] = state.to_dict()
                res_rep, finding = ToolRegistry.execute_tool("build_report", {}, context)
                state.report = res_rep["report"]
                state.update_stage("report", "Summarize Findings", "Building the Final Report", finding, 0.05)

            state.finish(status="COMPLETED")
            return state.to_dict()

        except Exception as e:
            state.add_warning(f"Agentic loop failed: {str(e)}")
            state.finish(status="FAILED")
            raise e

    @staticmethod
    def _get_allowed_actions(state: AgentState) -> List[str]:
        actions = []
        completed = state.completed_actions

        if "frame_task" not in completed:
            actions.append("frame_task")
            return actions

        if "prepare_data" not in completed:
            actions.append("prepare_data")
            return actions

        # Once data is prepared, agent can explore, inspect risks, improve features, or train
        if "inspect_target_balance" not in completed:
            actions.append("inspect_target_balance")
        if "explore_patterns" not in completed:
            actions.append("explore_patterns")
        if "inspect_feature_risk" not in completed:
            actions.append("inspect_feature_risk")
        if "improve_features" not in completed:
            actions.append("improve_features")
        if "train_models" not in completed:
            actions.append("train_models")

        # After models are trained
        if "train_models" in completed:
            if "inspect_model_result" not in completed:
                actions.append("inspect_model_result")
            if "audit_reliability" not in completed:
                actions.append("audit_reliability")

            # Check if suspicious dominance / perfect score exists to allow ablation
            leakage = state.leakage or {}
            sus_feats = leakage.get("suspicious_features_for_ablation", [])
            is_suspicious = state.models.get("best_model", {}).get("metrics", {}).get("accuracy", 0) >= 0.995 or bool(sus_feats)
            if is_suspicious and "ablate_suspicious_feature" not in completed and "audit_reliability" in completed:
                actions.append("ablate_suspicious_feature")

            if "explain_winner" not in completed:
                actions.append("explain_winner")
            if "build_report" not in completed and "audit_reliability" in completed:
                actions.append("build_report")
            if "build_report" in completed:
                actions.append("finish")

        if not actions:
            actions.append("finish")

        return actions

    @staticmethod
    def _get_stage_name_for_action(action: str) -> str:
        mapping = {
            "profile_dataset": "Understand the Data",
            "frame_task": "Define the Goal",
            "prepare_data": "Prepare the Dataset",
            "inspect_target_balance": "Explore the Evidence",
            "explore_patterns": "Explore the Evidence",
            "inspect_feature_risk": "Check Reliability",
            "improve_features": "Improve the Features",
            "train_models": "Compare Models",
            "inspect_model_result": "Compare Models",
            "audit_reliability": "Check Reliability",
            "ablate_suspicious_feature": "Check Reliability",
            "explain_winner": "Explain the Result",
            "build_report": "Summarize Findings",
            "finish": "Summarize Findings"
        }
        return mapping.get(action, "Workflow")
