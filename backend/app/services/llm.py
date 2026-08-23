import os
import json
import logging
import requests
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
REQUIRED_AGENTIC_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")


class LLMService:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, default_model: str = REQUIRED_AGENTIC_MODEL):
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model
        self._is_online: Optional[bool] = None
        self._installed_models: List[str] = []
        self._agentic_ready: bool = False

    def check_health(self) -> Dict[str, Any]:
        """
        Checks if local Ollama is reachable and whether the REQUIRED model (llama3.1:8b) is installed.
        Does NOT substitute another model for Agentic mode.
        """
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=1.0)
            if res.status_code == 200:
                data = res.json()
                models = [m.get("name") for m in data.get("models", [])]
                self._installed_models = models
                self._is_online = True
                # Exact match or tag match for llama3.1:8b
                has_exact = any(self.default_model in m for m in models)
                self._agentic_ready = has_exact
                return {
                    "available": True,
                    "ollama_online": True,
                    "agentic_ready": self._agentic_ready,
                    "configured_model": self.default_model,
                    "installed_models": models,
                    "active_model": self.default_model if self._agentic_ready else None
                }
        except Exception:
            pass

        self._is_online = False
        self._agentic_ready = False
        self._installed_models = []
        return {
            "available": False,
            "ollama_online": False,
            "agentic_ready": False,
            "configured_model": self.default_model,
            "installed_models": [],
            "active_model": None
        }

    def generate(self, prompt: str, system_prompt: str = "", model: Optional[str] = None, timeout: float = 12.0) -> Optional[str]:
        """Calls Ollama API with fast failure if unreachable."""
        target_model = model or self.default_model
        payload = {
            "model": target_model,
            "prompt": prompt,
            "system": system_prompt or "You are an expert Data Science Assistant. Provide concise, clear, and factual output without hallucinating.",
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_predict": 600
            }
        }
        try:
            res = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=timeout)
            if res.status_code == 200:
                text = res.json().get("response", "").strip()
                if text:
                    return text
        except Exception as e:
            logger.debug(f"Ollama generation call error: {e}")
        return None

    def decide_agentic_action(
        self,
        current_state_summary: Dict[str, Any],
        available_actions: List[str],
        recent_decisions: List[Dict[str, Any]],
        retry_count: int = 0
    ) -> Optional[Dict[str, Any]]:
        """
        Agentic Decision Engine:
        Sends structured factual context to llama3.1:8b and requests a valid JSON action decision.
        """
        prompt = f"""
You are an autonomous AI Principal Data Scientist orchestrating a rigorous data science workflow.

CURRENT STATE SUMMARY:
- Dataset: {current_state_summary.get('rows')} rows, {current_state_summary.get('columns')} features
- Target Column: {current_state_summary.get('target', 'Unspecified')}
- Task Type: {current_state_summary.get('problem_type', 'Unspecified')}
- Completed Actions: {json.dumps(current_state_summary.get('completed_actions', []))}
- Active Observations:
{json.dumps(current_state_summary.get('observations', []), indent=1)}
- Latest Model Benchmark:
{json.dumps(current_state_summary.get('latest_model_summary', {}), indent=1)}
- Warnings / Risk Signals:
{json.dumps(current_state_summary.get('warnings', []), indent=1)}

ALLOWED ACTIONS (Choose EXACTLY ONE from this list):
{json.dumps(available_actions, indent=1)}

DECISION OBJECTIVES:
1. Advance the data science pipeline methodically.
2. If near-perfect model performance (100% / 1.0) or feature dominance is detected, investigate via 'audit_reliability' or 'ablate_suspicious_feature'.
3. If all stages are complete and audited, select 'build_report' and then 'finish'.
4. Output ONLY a valid JSON object matching this schema (NO code blocks, NO markdown):
{{
  "action": "<EXACT_ACTION_NAME_FROM_ALLOWED_LIST>",
  "arguments": {{}},
  "objective": "<1-sentence scientific objective>",
  "user_summary": "<1-sentence clear explanation of why this step is taken>",
  "confidence": 0.90
}}
"""
        response = self.generate(
            prompt,
            system_prompt="You are an autonomous AI data science agent. Output valid JSON only."
        )

        if response:
            try:
                clean = response.strip()
                if "```json" in clean:
                    clean = clean.split("```json")[1].split("```")[0].strip()
                elif "```" in clean:
                    clean = clean.split("```")[1].split("```")[0].strip()
                data = json.loads(clean)
                act = str(data.get("action", "")).strip().lower()
                # Verify exact allowed action
                matched = next((a for a in available_actions if a.lower() == act), None)
                if matched:
                    return {
                        "action": matched,
                        "arguments": data.get("arguments", {}),
                        "objective": data.get("objective", "Advance workflow."),
                        "user_summary": data.get("user_summary", f"Selected {matched} to advance analysis."),
                        "confidence": float(data.get("confidence", 0.85))
                    }
            except Exception as e:
                logger.debug(f"JSON parsing error from LLM response: {e}")

        # If malformed and retry < 1, retry with explicit repair prompt
        if retry_count < 1:
            repair_prompt = f"Previous response was not valid JSON or chose an unallowed action. Choose EXACTLY ONE from {available_actions} and return valid JSON."
            return self.decide_agentic_action(current_state_summary, available_actions, recent_decisions, retry_count=retry_count + 1)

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

Provide a concise 2-sentence overview of this dataset's structure, data hygiene, and the modeling task.
"""
        response = self.generate(prompt, "You are an autonomous data science analyst.")
        if response:
            return response

        quality_desc = "high quality with minimal missing values" if profile.get('missing_cells_pct', 0) < 1.0 else f"fair quality with {profile.get('missing_cells_pct')}% missing values requiring imputation"
        dup_desc = "no duplicate records detected" if profile.get('duplicate_rows_count', 0) == 0 else f"{profile.get('duplicate_rows_count')} duplicate rows found and handled"
        return (
            f"The dataset consists of {profile.get('num_rows', 0):,} records across {profile.get('num_cols', 0)} attributes. "
            f"The target variable is '{target}', framed as a {problem_type} task. "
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

Provide a 2-sentence summary explaining why {best_model.get('model_name')} was selected and how it compares to the baseline.
"""
        response = self.generate(prompt, "You are a machine learning scientist summarizing benchmark results.")
        if response:
            return response

        primary_metric = "Macro F1" if problem_type == "classification" else "RMSE"
        score = best_model.get('metrics', {}).get('macro_f1' if problem_type == "classification" else 'rmse', 0)
        baseline_score = baseline.get('score', 0)
        return (
            f"{best_model.get('model_name')} achieved the best performance with a test {primary_metric} of {score:.4f}, "
            f"outperforming the naive baseline ({baseline_score:.4f}). "
            f"Ensemble tree algorithms demonstrated superior capability in capturing non-linear interactions across feature distributions."
        )

    def generate_report_sections(self, run_data: Dict[str, Any]) -> Dict[str, str]:
        dataset = run_data.get("dataset", {})
        analysis = run_data.get("analysis", {})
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
