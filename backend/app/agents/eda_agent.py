import pandas as pd
from typing import Dict, Any
from ..services.eda import EDAService
from ..services.llm import llm_service
from ..utils.helpers import sanitize_for_json


class EDAAgent:
    """
    EDA Agent
    Responsibilities:
    - Decides relevant statistical computations for the dataset problem type
    - Synthesizes distribution shapes, outliers, and collinearity
    - Generates concise, human-readable insights
    """
    def run_eda(self, df: pd.DataFrame, target_column: str, problem_type: str) -> Dict[str, Any]:
        eda_data = EDAService.generate_eda(df, target_column, problem_type)
        
        # Enhance findings with LLM synthesis if available
        raw_findings = eda_data.get("findings", [])
        enhanced_findings = llm_service.explain_eda(raw_findings, target_column, problem_type)
        eda_data["findings"] = enhanced_findings
        eda_data["agent"] = "EDA Agent"
        return sanitize_for_json(eda_data)


eda_agent = EDAAgent()
