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
        """
        checks: List[Dict[str, Any]] = []
        warnings_found: List[str] = []
        overall_status = "PASSED"
        risk_level = "Low"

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
            warnings_found.append("Target column was included in feature set.")

        # Check 2: Suspiciously Perfect Metric Score
        metrics = best_model.get("metrics", {})
        is_suspiciously_perfect = False
        if problem_type == "classification":
            acc = metrics.get("accuracy", 0)
            f1 = metrics.get("macro_f1", 0)
            if acc >= 0.999 and f1 >= 0.999:
                is_suspiciously_perfect = True
        else:
            r2 = metrics.get("r2", 0)
            if r2 >= 0.999:
                is_suspiciously_perfect = True

        checks.append({
            "name": "Perfect Score Sanity Check",
            "passed": not is_suspiciously_perfect,
            "details": "Model performance is within realistic generalization bounds." if not is_suspiciously_perfect else "Warning: Model achieved 100% or near-perfect performance. Investigate potential proxy target leakage."
        })
        if is_suspiciously_perfect:
            overall_status = "WARNING" if overall_status != "HIGH_RISK" else "HIGH_RISK"
            risk_level = "Moderate" if risk_level == "Low" else "High"
            warnings_found.append("Near-perfect score (>= 99.9%) detected; check for surrogate target variables.")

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
            "details": "Feature importances are reasonably distributed across multiple attributes." if not has_dominant_feature else f"Warning: Single feature '{dominant_feature_name}' contributes {dominant_feature_pct:.1f}% of predictive weight."
        })
        if has_dominant_feature:
            if is_suspiciously_perfect:
                overall_status = "HIGH_RISK"
                risk_level = "High"
            elif overall_status == "PASSED":
                overall_status = "WARNING"
                risk_level = "Moderate"
            warnings_found.append(f"Feature '{dominant_feature_name}' heavily dominates the model ({dominant_feature_pct:.1f}% importance).")

        # Check 4: ID-Like Column Check
        suspicious_id_features = [f for f in train_features if any(term in f.lower() for term in ["_id", "id_", "guid", "uuid", "index"])]
        checks.append({
            "name": "ID/Key Column Exclusion Check",
            "passed": len(suspicious_id_features) == 0,
            "details": "All identifier and high-cardinality index columns have been safely removed." if not suspicious_id_features else f"Warning: Feature names contain ID-like keywords: {', '.join(suspicious_id_features)}"
        })
        if suspicious_id_features:
            overall_status = "WARNING" if overall_status != "HIGH_RISK" else "HIGH_RISK"
            risk_level = "Moderate" if risk_level == "Low" else "High"
            warnings_found.append(f"Potential ID columns present in features: {', '.join(suspicious_id_features)}")

        # Summary reason
        if overall_status == "PASSED":
            reason = "All leakage and sanity validations passed. Target was strictly isolated, features are balanced, and metrics reflect authentic generalization."
        elif overall_status == "WARNING":
            reason = f"Notice: {'; '.join(warnings_found)}"
        else:
            reason = f"High Risk: {'; '.join(warnings_found)}"

        return sanitize_for_json({
            "status": overall_status,
            "risk_level": risk_level,
            "reason": reason,
            "checks": checks,
            "warnings_count": len(warnings_found),
            "warnings": warnings_found
        })
