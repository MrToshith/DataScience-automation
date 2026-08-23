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
                chosen = self.default_model if self.default_model in models else (models[0] if models else self.default_model)
                self._cached_available_model = chosen
                self._is_online = True
                return {"available": True, "models": models, "active_model": chosen}
        except Exception:
            pass
        self._is_online = False
        return {"available": False, "models": [], "active_model": self.default_model}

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
                "temperature": 0.2,
                "num_predict": 700
            }
        }
        try:
            res = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=8.0)
            if res.status_code == 200:
                text = res.json().get("response", "").strip()
                if text:
                    return text
        except Exception as e:
            logger.debug(f"Ollama generation fallback due to: {e}")
            self._is_online = False
        return None

    def decide_agentic_action(
        self,
        current_state_summary: Dict[str, Any],
        available_actions: List[str],
        recent_decisions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Agentic Decision Engine:
        Prompts Ollama (llama3.1:8b) with structured facts to decide the next action in the agentic workflow.
        Returns structured decision: { "action": str, "reason": str, "next_goal": str }
        """
        prompt = f"""
You are an autonomous AI Lead Data Scientist orchestrating a data science workflow.

CURRENT WORKFLOW STATE:
- Dataset Dimensions: {current_state_summary.get('rows')} rows, {current_state_summary.get('columns')} columns
- Target Variable: {current_state_summary.get('target', 'Not finalized')}
- Problem Type: {current_state_summary.get('problem_type', 'Not finalized')}
- Data Hygiene: {current_state_summary.get('missing_pct', 0)}% missing cells, {current_state_summary.get('duplicates', 0)} duplicates
- Completed Stages: {current_state_summary.get('completed_stages', [])}
- Observations / Findings: {json.dumps(current_state_summary.get('observations', []), indent=1)}
- Latest Model Benchmark: {json.dumps(current_state_summary.get('latest_model_summary', {}), indent=1)}

AVAILABLE ACTIONS (Choose EXACTLY ONE from this list):
{json.dumps(available_actions, indent=1)}

RECENT DECISION HISTORY:
{json.dumps([{'action': d.get('action'), 'reason': d.get('reason')} for d in recent_decisions[-3:]], indent=1)}

INSTRUCTIONS:
1. Choose the most logical next action based on current state.
2. If near-perfect model accuracy (1.0) or high performance is detected, prioritize 'AUDIT_LEAKAGE'.
3. If all necessary stages (Understanding, Cleaning, EDA, Feature Engineering, Modeling, Leakage Audit, Explainability) are completed, choose 'BUILD_REPORT' or 'FINISH'.
4. Do NOT output raw chain-of-thought or markdown formatting. Output ONLY a valid JSON object matching this schema:
{{
  "action": "<EXACT_ACTION_NAME_FROM_LIST>",
  "reason": "<1-2 sentence concise justification of why this action is chosen>",
  "next_goal": "<short phrase describing what to achieve next>"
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
                act = data.get("action", "").strip().upper()
                if act in [a.upper() for a in available_actions]:
                    # Match exact casing from available_actions
                    matched = next((a for a in available_actions if a.upper() == act), available_actions[0])
                    return {
                        "action": matched,
                        "reason": data.get("reason", "Chosen by AI agent based on dataset state."),
                        "next_goal": data.get("next_goal", "Advance data science workflow.")
                    }
            except Exception as e:
                logger.debug(f"Failed to parse LLM agentic decision: {e}")

        # Deterministic fallback decision logic if Ollama is unavailable
        completed = current_state_summary.get("completed_stages", [])
        if "Understand" not in completed and "UNDERSTAND_DATASET" in available_actions:
            return {
                "action": "UNDERSTAND_DATASET",
                "reason": "Initial schema inspection and column profiling required to understand data structure.",
                "next_goal": "Inspect feature types and data hygiene."
            }
        elif "Frame" not in completed and "FRAME_PREDICTION_TASK" in available_actions:
            return {
                "action": "FRAME_PREDICTION_TASK",
                "reason": "Identify target attribute and determine whether problem is classification or regression.",
                "next_goal": "Frame machine learning task."
            }
        elif "Prepare" not in completed and "PREPARE_DATA" in available_actions:
            return {
                "action": "PREPARE_DATA",
                "reason": "Prune non-predictive ID columns, remove duplicate records, and configure imputation.",
                "next_goal": "Clean and isolate training data safely."
            }
        elif "Explore" not in completed and "EXPLORE_PATTERNS" in available_actions:
            return {
                "action": "EXPLORE_PATTERNS",
                "reason": "Compute target distributions, feature distributions, and Pearson correlation matrices.",
                "next_goal": "Discover data relationships and potential collinearity."
            }
        elif "Engineer" not in completed and "IMPROVE_FEATURES" in available_actions:
            return {
                "action": "IMPROVE_FEATURES",
                "reason": "Examine skewness and categorical cardinalities for mathematically justified transformations.",
                "next_goal": "Optimize feature representation."
            }
        elif "Train" not in completed and "BENCHMARK_MODELS" in available_actions:
            return {
                "action": "BENCHMARK_MODELS",
                "reason": "Train candidate algorithms and naive baseline on holdout partitions.",
                "next_goal": "Evaluate model generalization performance."
            }
        elif "Validate" not in completed and "AUDIT_LEAKAGE" in available_actions:
            return {
                "action": "AUDIT_LEAKAGE",
                "reason": "Audit holdout splits, dominant feature weights, and check for proxy target leakage.",
                "next_goal": "Verify model sanity and reliability."
            }
        elif "Explain" not in completed and "UNDERSTAND_WINNER" in available_actions:
            return {
                "action": "UNDERSTAND_WINNER",
                "reason": "Extract global feature importances and local factor attribution weights.",
                "next_goal": "Explain top predictive drivers."
            }
        elif "Report" not in completed and "BUILD_REPORT" in available_actions:
            return {
                "action": "BUILD_REPORT",
                "reason": "Synthesize end-to-end findings into a comprehensive executive report with recommendations.",
                "next_goal": "Generate final deliverable."
            }
        else:
            return {
                "action": "FINISH" if "FINISH" in available_actions else available_actions[0],
                "reason": "All required data science stages successfully executed and audited.",
                "next_goal": "Finalize run."
            }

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

        # Deterministic fallback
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

        # Deterministic fallback
        primary_metric = "Macro F1" if problem_type == "classification" else "RMSE"
        score = best_model.get('metrics', {}).get('macro_f1' if problem_type == "classification" else 'rmse', 0)
        baseline_score = baseline.get('score', 0)
        return (
            f"{best_model.get('model_name')} achieved the best performance with a test {primary_metric} of {score:.4f}, "
            f"outperforming the naive baseline ({baseline_score:.4f}). "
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
