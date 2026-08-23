from typing import Dict, Any
from ..services.profiler import ProfilerService
from ..services.llm import llm_service
from ..utils.helpers import sanitize_for_json


class AnalystAgent:
    """
    Dataset Analyst Agent
    Responsibilities:
    - Inspects column schema and data hygiene
    - Identifies target column and frames the ML problem (Classification vs Regression)
    - Distinguishes numeric, categorical, and ID-like fields
    - Explains reasoning clearly
    """
    def analyze(self, profile: Dict[str, Any], user_target: str = None, user_problem_type: str = None) -> Dict[str, Any]:
        target = user_target or profile.get("detected_target")
        problem_type = user_problem_type or profile.get("detected_problem_type", "classification")

        if not target and profile.get("columns"):
            target = profile["columns"][-1]["name"]

        # Validate target exists in columns
        col_names = [c["name"] for c in profile.get("columns", [])]
        if target not in col_names and col_names:
            target = col_names[-1]

        # Find target column profile
        target_col_profile = next((c for c in profile.get("columns", []) if c["name"] == target), None)
        
        # Determine problem type if not user-specified
        if not user_problem_type and target_col_profile:
            if target_col_profile["inferred_type"] in ["categorical", "boolean"]:
                problem_type = "classification"
            elif target_col_profile["inferred_type"] == "numeric":
                if target_col_profile["unique_count"] <= 10:
                    problem_type = "classification"
                else:
                    problem_type = "regression"

        # Ask LLM for natural language interpretation
        llm_explanation = llm_service.explain_dataset(profile, target, problem_type)

        numeric_cols = [c["name"] for c in profile.get("columns", []) if c["inferred_type"] == "numeric" and c["name"] != target]
        cat_cols = [c["name"] for c in profile.get("columns", []) if c["inferred_type"] in ["categorical", "boolean"] and c["name"] != target]
        id_cols = [c["name"] for c in profile.get("columns", []) if c.get("is_id_candidate", False)]

        return sanitize_for_json({
            "agent": "Dataset Analyst Agent",
            "target_column": target,
            "problem_type": problem_type,
            "numeric_features": numeric_cols,
            "categorical_features": cat_cols,
            "id_columns": id_cols,
            "explanation": llm_explanation,
            "decision": {
                "selected_target": target,
                "problem_type": problem_type,
                "confidence": 0.95 if target_col_profile and not target_col_profile["is_id_candidate"] else 0.80
            }
        })


analyst_agent = AnalystAgent()
