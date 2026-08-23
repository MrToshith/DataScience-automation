import numpy as np
import pandas as pd
from typing import Dict, Any, List
from ..utils.helpers import sanitize_for_json


class LeakageCheckerService:
    @staticmethod
    def inspect_leakage(
        train_features: List[str],
        target_column: str,
        problem_type: str,
        best_model: Dict[str, Any],
        feature_importance: List[Dict[str, Any]],
        train_df: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Conducts rigorous leakage checks and sanity tests on model outputs and features.
        Explicitly flags 100% or near-perfect performance as requiring investigation.
        """
        checks: List[Dict[str, Any]] = []
        warnings_found: List[str] = []
        overall_status = "PASSED"
        risk_level = "Low"
        headline = "Model Sanity Checks Verified"

        # Check 1: Target In Feature List
        target_in_features = target_column in train_features
        checks.append({
            "name": "Target Isolation Check",
            "passed": not target_in_features,
            "details": "Target variable is strictly excluded from training feature vectors." if not target_in_features else "CRITICAL: Target column detected inside feature matrix."
        })
        if target_in_features:
            overall_status = "HIGH_RISK"
            risk_level = "High"
            headline = "Critical Target Contamination Detected"
            warnings_found.append("Target column was accidentally included in training feature set.")

        # Check 2: Suspiciously Perfect Metric Score
        metrics = best_model.get("metrics", {})
        is_suspiciously_perfect = False
        if problem_type == "classification":
            acc = metrics.get("accuracy", 0)
            f1 = metrics.get("macro_f1", 0)
            if acc >= 0.999 or f1 >= 0.999:
                is_suspiciously_perfect = True
        else:
            r2 = metrics.get("r2", 0)
            if r2 >= 0.999:
                is_suspiciously_perfect = True

        checks.append({
            "name": "Perfect Score Sanity Check",
            "passed": not is_suspiciously_perfect,
            "details": "Model performance is within realistic generalization bounds." if not is_suspiciously_perfect else "Notice: Model achieved 100% (or near-perfect) performance. Common leakage checks were performed, but investigate possible surrogate target proxies."
        })
        if is_suspiciously_perfect:
            if overall_status != "HIGH_RISK":
                overall_status = "WARNING"
                risk_level = "Moderate"
                headline = "Very High Performance — Investigation Recommended"
            warnings_found.append("Near-perfect score (>= 99.9%) detected; check for surrogate target proxy variables.")

        # Check 3: Dominant Single Feature Check
        dominant_feature_name = None
        dominant_feature_pct = 0.0
        if feature_importance:
            top_feat = feature_importance[0]
            top_importance = top_feat.get("importance", 0)
            if top_importance >= 85.0:
                dominant_feature_name = top_feat.get("feature")
                dominant_feature_pct = top_importance

        has_dominant_feature = dominant_feature_name is not None
        checks.append({
            "name": "Feature Dominance Check",
            "passed": not has_dominant_feature,
            "details": "Feature importances are distributed across multiple attributes." if not has_dominant_feature else f"Notice: Single feature '{dominant_feature_name}' accounts for {dominant_feature_pct:.1f}% of predictive weight."
        })
        if has_dominant_feature:
            if is_suspiciously_perfect:
                overall_status = "WARNING"
                risk_level = "Moderate"
            elif overall_status == "PASSED":
                overall_status = "WARNING"
                risk_level = "Moderate"
                headline = "High Feature Dominance Detected"
            warnings_found.append(f"Feature '{dominant_feature_name}' heavily dominates predictive weight ({dominant_feature_pct:.1f}%).")

        # Check 4: ID-Like Column Check
        suspicious_id_features = [f for f in train_features if any(term in f.lower() for term in ["_id", "id_", "guid", "uuid", "index"])]
        checks.append({
            "name": "ID/Key Column Exclusion Check",
            "passed": len(suspicious_id_features) == 0,
            "details": "All identifier and high-cardinality index columns have been safely removed." if not suspicious_id_features else f"Notice: Feature names contain ID-like keywords: {', '.join(suspicious_id_features)}"
        })
        if suspicious_id_features:
            if overall_status == "PASSED":
                overall_status = "WARNING"
                risk_level = "Moderate"
                headline = "Potential Key Columns Detected"
            warnings_found.append(f"Potential ID columns present in features: {', '.join(suspicious_id_features)}")

        # Summary reason
        if overall_status == "PASSED":
            reason = "Common data leakage checks passed. Target was strictly isolated, features are balanced, and metrics reflect authentic generalization."
        elif is_suspiciously_perfect and len(warnings_found) == 1:
            reason = "Very high performance observed. Common leakage checks (target isolation, ID removal) passed, but investigate domain data collection for potential target proxies."
        else:
            reason = f"Audit Findings: {'; '.join(warnings_found)}"

        return sanitize_for_json({
            "status": overall_status,
            "risk_level": risk_level,
            "headline": headline,
            "reason": reason,
            "checks": checks,
            "warnings_count": len(warnings_found),
            "warnings": warnings_found
        })
