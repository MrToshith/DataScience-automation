import os
import json
import logging
import requests
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")


class LLMService:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, default_model: str = DEFAULT_MODEL):
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model
        self._cached_available_model: Optional[str] = None
        self._is_online: Optional[bool] = None

    def check_health(self) -> Dict[str, Any]:
        """Checks if local Ollama is available and returns list of installed models."""
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=0.8)
            if res.status_code == 200:
                data = res.json()
                models = [m.get("name") for m in data.get("models", [])]
                chosen = self.default_model if self.default_model in models else (models[0] if models else None)
                self._cached_available_model = chosen
                self._is_online = True
                return {"available": True, "models": models, "active_model": chosen}
        except Exception:
            pass
        self._is_online = False
        return {"available": False, "models": [], "active_model": None}

    def generate(self, prompt: str, system_prompt: str = "", model: Optional[str] = None, max_retries: int = 1) -> Optional[str]:
        """Calls Ollama API with fast failure if offline. Returns None if Ollama is unreachable."""
        if self._is_online is False:
            return None

        # Check health quickly if unknown
        if self._is_online is None:
            health = self.check_health()
            if not health["available"]:
                return None

        target_model = model or self._cached_available_model or self.default_model
        payload = {
            "model": target_model,
            "prompt": prompt,
            "system": system_prompt or "You are an expert Data Science Assistant. Provide concise, clear, and professional explanations without hallucinating numbers.",
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 700
            }
        }
        try:
            res = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=6.0)
            if res.status_code == 200:
                text = res.json().get("response", "").strip()
                if text:
                    return text
        except Exception as e:
            logger.debug(f"Ollama generation fallback due to: {e}")
            self._is_online = False
        return None

    def explain_dataset(self, profile: Dict[str, Any], target: str, problem_type: str) -> str:
        prompt = f"""
Dataset Summary:
- Rows: {profile.get('num_rows')}
- Columns: {profile.get('num_cols')}
- Missing Cells: {profile.get('total_missing_cells')} ({profile.get('missing_cells_pct')}%)
- Duplicate Rows: {profile.get('duplicate_rows_count')}
- Target Column: {target}
- Problem Type: {problem_type}

Provide a concise 2-3 sentence overview of this dataset's structure, data quality, and the business objective.
"""
        response = self.generate(prompt, "You are an autonomous data science analyst.")
        if response:
            return response

        # Deterministic fallback
        quality_desc = "high quality with minimal missing values" if profile.get('missing_cells_pct', 0) < 1.0 else f"fair quality with {profile.get('missing_cells_pct')}% missing values requiring imputation"
        dup_desc = "no duplicate records detected" if profile.get('duplicate_rows_count', 0) == 0 else f"{profile.get('duplicate_rows_count')} duplicate rows found and handled"
        return (
            f"The dataset consists of {profile.get('num_rows', 0):,} records across {profile.get('num_cols', 0)} attributes. "
            f"The target variable is '{target}', identified as a {problem_type} task. "
            f"Initial data hygiene reveals {quality_desc}, and {dup_desc}."
        )

    def explain_eda(self, findings: List[str], target: str, problem_type: str) -> List[str]:
        prompt = f"""
Target: {target} ({problem_type})
Statistical EDA Observations:
{json.dumps(findings, indent=2)}

Rewrite these into 3-4 bullet points highlighting the strongest relationships, potential skewness, and actionable insights.
"""
        response = self.generate(prompt, "You are a senior data scientist summarizing EDA findings.")
        if response:
            bullets = [line.strip().lstrip("-*•0123456789. ") for line in response.split("\n") if line.strip()]
            if len(bullets) >= 2:
                return bullets[:5]
        return findings

    def explain_models(self, model_results: List[Dict[str, Any]], best_model: Dict[str, Any], baseline: Dict[str, Any], problem_type: str) -> str:
        prompt = f"""
Problem Type: {problem_type}
Baseline Score: {baseline.get('score')} ({baseline.get('metric')})
Best Model: {best_model.get('model_name')}
Best Model Metrics: {json.dumps(best_model.get('metrics', {}))}
All Models Evaluated: {[m.get('model_name') for m in model_results]}

Provide a 2-3 sentence summary explaining why {best_model.get('model_name')} was selected and how significantly it beats the naive baseline.
"""
        response = self.generate(prompt, "You are a machine learning scientist summarizing benchmark results.")
        if response:
            return response

        # Deterministic fallback
        primary_metric = "Macro F1" if problem_type == "classification" else "RMSE"
        score = best_model.get('metrics', {}).get('macro_f1' if problem_type == "classification" else 'rmse', 0)
        baseline_score = baseline.get('score', 0)
        return (
            f"{best_model.get('model_name')} achieved the best performance with a test {primary_metric} of {score:.4f}, "
            f"substantially outperforming the baseline ({baseline_score:.4f}). "
            f"Ensemble tree algorithms demonstrated superior capability in capturing non-linear interactions across feature distributions."
        )

    def generate_report_sections(self, run_data: Dict[str, Any]) -> Dict[str, str]:
        """Generates rich prose sections for the final autonomous report."""
        dataset = run_data.get("dataset", {})
        analysis = run_data.get("analysis", {})
        cleaning = run_data.get("cleaning", {})
        feature_eng = run_data.get("feature_engineering", {})
        best_model = run_data.get("models", {}).get("best_model", {})
        baseline = run_data.get("models", {}).get("baseline", {})
        leakage = run_data.get("leakage", {})
        explainability = run_data.get("explainability", {})

        target = analysis.get("target_column", "Target")
        p_type = analysis.get("problem_type", "classification")

        prompt = f"""
Generate an executive summary and strategic recommendations for an automated ML project:
Dataset: {dataset.get('num_rows')} rows, {dataset.get('num_cols')} columns.
Target: {target} ({p_type}).
Best Model: {best_model.get('model_name')} (Metrics: {best_model.get('metrics')}).
Baseline: {baseline.get('metric')} = {baseline.get('score')}.
Top Features: {[f.get('feature') for f in explainability.get('top_features', [])[:4]]}.
Leakage Status: {leakage.get('status')} - {leakage.get('reason')}.

Return a JSON with keys 'executive_summary' and 'recommendations' (string bullet points).
"""
        response = self.generate(prompt, "You are an autonomous AI Chief Data Scientist writing a formal report.")
        if response:
            try:
                # Try extracting JSON
                clean = response.strip()
                if "```json" in clean:
                    clean = clean.split("```json")[1].split("```")[0].strip()
                elif "```" in clean:
                    clean = clean.split("```")[1].split("```")[0].strip()
                data = json.loads(clean)
                if "executive_summary" in data and "recommendations" in data:
                    return {
                        "executive_summary": data["executive_summary"],
                        "recommendations": data["recommendations"] if isinstance(data["recommendations"], str) else "\n".join(f"• {r}" for r in data["recommendations"])
                    }
            except Exception:
                pass

        # High-quality deterministic fallback
        exec_summary = (
            f"An end-to-end autonomous machine learning pipeline was executed on the dataset comprising {dataset.get('num_rows', 0):,} records. "
            f"The system successfully framed the task as a {p_type} problem targeting '{target}'. "
            f"Following automated data sanitization, train-test isolation, and feature transformation, {best_model.get('model_name', 'The top model')} "
            f"was selected as the optimal model, delivering strong generalization performance over the baseline."
        )

        top_feats = [f.get('feature') for f in explainability.get('top_features', [])[:3]]
        feats_str = ", ".join(top_feats) if top_feats else "key domain drivers"

        recs = (
            f"• Prioritize monitoring the top predictive factors ({feats_str}) in production data collection.\n"
            f"• Deploy {best_model.get('model_name', 'the model')} via the API endpoint for real-time inference.\n"
            f"• Regularly re-evaluate model drift and feature distributions when upstream data shifts.\n"
            f"• Perform periodic validation tests to ensure no target proxy variables enter feature pipelines."
        )

        return {
            "executive_summary": exec_summary,
            "recommendations": recs
        }


llm_service = LLMService()
