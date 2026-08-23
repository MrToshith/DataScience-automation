from typing import Dict, Any
from ..services.cleaner import CleanerService
from ..utils.helpers import sanitize_for_json


class CleaningAgent:
    """
    Data Cleaning Agent
    Responsibilities:
    - Formulates deterministic cleaning decisions
    - Prunes non-predictive identifier and zero-variance columns
    - Selects robust imputation and encoding strategies
    - Returns structured rationale
    """
    def plan(self, profile: Dict[str, Any], target_column: str) -> Dict[str, Any]:
        cleaning_plan = CleanerService.plan_cleaning(profile, target_column)
        
        reasoning = []
        if cleaning_plan.get("dropped_columns"):
            reasoning.append(f"Pruned {len(cleaning_plan['dropped_columns'])} identifier/constant column(s) to eliminate noise and spurious correlations.")
        if cleaning_plan.get("imputation_plan"):
            reasoning.append("Configured median imputation for numerical features and mode imputation for categorical attributes to preserve sample size.")
        if cleaning_plan.get("scaling_plan"):
            reasoning.append("Configured standard scaling to ensure uniform magnitude across numerical dimensions.")

        cleaning_plan["agent_reasoning"] = " ".join(reasoning) if reasoning else "Data hygiene meets standard pipeline criteria without requiring structural pruning."
        cleaning_plan["agent"] = "Data Cleaning Agent"
        return sanitize_for_json(cleaning_plan)


cleaning_agent = CleaningAgent()
