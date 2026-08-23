from typing import Dict, Any, List
from .llm import llm_service
from ..utils.helpers import sanitize_for_json


class ReportService:
    @staticmethod
    def generate_report(run_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Synthesizes all pipeline outputs into a comprehensive, structured data science report.
        Integrates LLM-crafted prose with exact factual metrics.
        """
        dataset = run_data.get("dataset", {})
        analysis = run_data.get("analysis", {})
        cleaning = run_data.get("cleaning", {})
        eda = run_data.get("eda", {})
        feature_eng = run_data.get("feature_engineering", {})
        models_data = run_data.get("models", {})
        leakage = run_data.get("leakage", {})
        explainability = run_data.get("explainability", {})

        target = analysis.get("target_column", "Target")
        problem_type = analysis.get("problem_type", "classification")
        best_model = models_data.get("best_model", {})
        baseline = models_data.get("baseline", {})

        # Ask LLM service for narrative prose (with built-in deterministic fallback)
        narratives = llm_service.generate_report_sections(run_data)

        # Build sections
        report = {
            "title": f"Autonomous Data Science Report: {dataset.get('filename', 'Dataset')}",
            "generated_at": run_data.get("created_at"),
            "problem_type": problem_type,
            "target_column": target,
            "executive_summary": narratives.get("executive_summary", ""),
            "dataset_overview": {
                "filename": dataset.get("filename"),
                "num_rows": dataset.get("num_rows"),
                "num_cols": dataset.get("num_cols"),
                "missing_cells_pct": dataset.get("missing_cells_pct"),
                "duplicate_rows": dataset.get("duplicate_rows_count"),
                "detected_target": target,
                "problem_type": problem_type
            },
            "data_quality_and_cleaning": {
                "actions_taken": cleaning.get("actions_taken", []),
                "dropped_columns": cleaning.get("dropped_columns", []),
                "usable_features_count": len(cleaning.get("usable_features", []))
            },
            "eda_findings": eda.get("findings", []),
            "feature_engineering": {
                "total_transformations": feature_eng.get("total_transformations", 0),
                "summary": feature_eng.get("summary", "No transformations required."),
                "details": feature_eng.get("transformations", [])
            },
            "model_comparison": {
                "candidate_models": models_data.get("models", []),
                "baseline": baseline
            },
            "best_model": {
                "model_name": best_model.get("model_name"),
                "metrics": best_model.get("metrics", {}),
                "improvement_vs_baseline": models_data.get("improvement_percentage_points") if problem_type == "classification" else models_data.get("error_reduction_percentage")
            },
            "explainability": {
                "top_features": explainability.get("top_features", [])[:6]
            },
            "validation_and_sanity": {
                "status": leakage.get("status", "PASSED"),
                "risk_level": leakage.get("risk_level", "Low"),
                "reason": leakage.get("reason", "All checks passed."),
                "checks": leakage.get("checks", []),
                "warnings": leakage.get("warnings", [])
            },
            "strategic_recommendations": narratives.get("recommendations", "")
        }

        return sanitize_for_json(report)
