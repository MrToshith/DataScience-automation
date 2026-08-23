import pandas as pd
from typing import Dict, Any, Tuple
from ..services.feature_engineering import FeatureEngineeringService
from ..utils.helpers import sanitize_for_json


class FeatureAgent:
    """
    Feature Engineering Agent
    Responsibilities:
    - Inspects skewness, date/time features, cardinality, and collinearity
    - Decides whether mathematical transformations are mathematically justified
    - Applies transformations fitted strictly on training data
    - Never invents meaningless or ungrounded transformations
    """
    def engineer_features(
        self, train_df: pd.DataFrame, test_df: pd.DataFrame, target_column: str
    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
        train_out, test_out, fe_summary = FeatureEngineeringService.apply_feature_engineering(
            train_df, test_df, target_column
        )
        fe_summary["agent"] = "Feature Engineering Agent"
        return train_out, test_out, sanitize_for_json(fe_summary)


feature_agent = FeatureAgent()
