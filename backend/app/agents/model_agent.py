import pandas as pd
from typing import Dict, Any
from ..services.modeling import ModelingService
from ..services.llm import llm_service
from ..utils.helpers import sanitize_for_json


class ModelAgent:
    """
    Model Selection & Training Agent
    Responsibilities:
    - Trains baseline and candidate algorithmic families (Linear, Tree, Ensembles)
    - Benchmarks on untouched holdout split
    - Selects the optimal model using problem-aligned metric (Macro F1 / RMSE)
    - Explains why the winning model succeeded
    """
    def train_and_select(
        self, df_train: pd.DataFrame, df_test: pd.DataFrame, target_column: str, problem_type: str, run_id: str
    ) -> Dict[str, Any]:
        results = ModelingService.train_and_evaluate(df_train, df_test, target_column, problem_type, run_id)
        
        # Add LLM commentary
        best_m = results.get("best_model", {})
        baseline_m = results.get("baseline", {})
        models_list = results.get("models", [])
        
        reasoning = llm_service.explain_models(models_list, best_m, baseline_m, problem_type)
        results["agent_reasoning"] = reasoning
        results["agent"] = "Model Selection Agent"
        return sanitize_for_json(results)


model_agent = ModelAgent()
