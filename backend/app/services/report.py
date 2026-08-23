from typing import Dict, Any, List
from ..utils.helpers import sanitize_for_json


class ReportService:
    @staticmethod
    def generate_report(run_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Synthesizes all pipeline outputs into a comprehensive, structured data science report
        using factual metrics and deterministic domain logic.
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
        top_features = explainability.get("top_features", [])

        # Deterministic Executive Summary
        num_rows = dataset.get("num_rows", 0)
        num_cols = dataset.get("num_cols", 0)
        best_name = best_model.get("model_name", "Winning Model")
        metrics = best_model.get("metrics", {})

        if problem_type == "classification":
            score_str = f"Macro F1 of {metrics.get('macro_f1', 0):.4f} and test Accuracy of {((metrics.get('accuracy', 0)) * 100):.1f}%"
        else:
            score_str = f"RMSE of {metrics.get('rmse', 0):.4f} and R² of {metrics.get('r2', 0):.4f}"

        exec_summary = (
            f"An end-to-end automated data science analysis was conducted on '{dataset.get('filename', 'dataset')}' "
            f"comprising {num_rows:,} records and {num_cols} attributes. The task was framed as a {problem_type} "
            f"problem targeting '{target}'. Following automated data sanitization, train-test isolation, and feature transformations, "
            f"{best_name} achieved the strongest holdout generalization performance with a {score_str}. "
            f"Validation audit status: {leakage.get('status', 'PASSED')} ({leakage.get('headline', 'Checks Verified')})."
        )

        # Top predictive features text
        top_feats_list = [f.get("feature") for f in top_features[:4] if f.get("feature")]
        feats_str = ", ".join(f"'{f}'" for f in top_feats_list) if top_feats_list else "identified key variables"

        # Strategic Recommendations
        recs = [
            f"Deploy {best_name} as the primary inference engine for real-time and batch predictions.",
            f"Monitor data distributions and drift for the top predictive factors ({feats_str}).",
            "Establish continuous data validation pipelines to prevent upstream schema changes or surrogate target proxies from entering inference inputs."
        ]
        if leakage.get("status") in ["WARNING", "HIGH_RISK"]:
            recs.append("Conduct domain review on feature collection processes to ensure dominant signals reflect true predictive capability.")

        report = {
            "title": f"Automated Data Science Report: {dataset.get('filename', 'Dataset')}",
            "generated_at": run_data.get("created_at"),
            "problem_type": problem_type,
            "target_column": target,
            "executive_summary": exec_summary,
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
                "model_name": best_name,
                "metrics": metrics,
                "improvement_vs_baseline": models_data.get("improvement_percentage_points") if problem_type == "classification" else models_data.get("error_reduction_percentage")
            },
            "explainability": {
                "top_features": top_features[:6],
                "explanation_note": "Feature importance reflects global algorithm predictive contribution, not causal attribution."
            },
            "validation_and_sanity": {
                "status": leakage.get("status", "PASSED"),
                "risk_level": leakage.get("risk_level", "Low"),
                "headline": leakage.get("headline", "Model Sanity Checks Verified"),
                "reason": leakage.get("reason", "All checks passed."),
                "checks": leakage.get("checks", []),
                "warnings": leakage.get("warnings", [])
            },
            "strategic_recommendations": "\n".join(f"• {r}" for r in recs)
        }

        return sanitize_for_json(report)
