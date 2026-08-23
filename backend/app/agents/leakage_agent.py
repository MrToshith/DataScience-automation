import pandas as pd
from typing import Dict, Any, List
from ..services.leakage import LeakageCheckerService
from ..utils.helpers import sanitize_for_json


class LeakageAgent:
    """
    Leakage & Sanity Check Agent
    Responsibilities:
    - Verifies train/test partition integrity
    - Detects potential surrogate target proxy leakage
    - Identifies suspiciously perfect metrics (1.0) and dominant single features
    - Flags risk ratings transparently
    """
    def audit(
        self,
        train_features: List[str],
        target_column: str,
        problem_type: str,
        best_model: Dict[str, Any],
        feature_importance: List[Dict[str, Any]],
        train_df: pd.DataFrame
    ) -> Dict[str, Any]:
        audit_result = LeakageCheckerService.inspect_leakage(
            train_features, target_column, problem_type, best_model, feature_importance, train_df
        )
        audit_result["agent"] = "Leakage & Sanity Check Agent"
        return sanitize_for_json(audit_result)


leakage_agent = LeakageAgent()
