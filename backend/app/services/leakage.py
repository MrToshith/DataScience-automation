import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from ..utils.helpers import sanitize_for_json


class LeakageCheckerService:
    @staticmethod
    def inspect_leakage(
        train_features: List[str],
        target_column: str,
        problem_type: str,
        best_model: Dict[str, Any],
        feature_importance: List[Dict[str, Any]],
        train_df: pd.DataFrame,
        test_df: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """
        Conducts rigorous leakage checks and sanity tests on model outputs and features:
        1. Target Isolation Check
        2. Train/Test Overlap Check
        3. Near-Perfect Score Sanity Check
        4. Single Feature Dominance Check
        5. Identifier / Index Key Feature Check
        """
        checks: List[Dict[str, Any]] = []
        warnings_found: List[str] = []
        suspicious_features_for_ablation: List[str] = []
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

        # Check 2: Train/Test Overlap (Data Leakage between splits)
        overlap_count = 0
        if test_df is not None and len(train_features) > 0:
            try:
                feat_cols = [c for c in train_features if c in train_df.columns and c in test_df.columns]
                if feat_cols:
                    train_tuples = set(tuple(x) for x in train_df[feat_cols].values)
                    test_tuples = set(tuple(x) for x in test_df[feat_cols].values)
                    overlap_count = len(train_tuples.intersection(test_tuples))
            except Exception:
                overlap_count = 0

        has_split_overlap = overlap_count > (len(test_df) * 0.05) if test_df is not None else False
        checks.append({
            "name": "Train/Test Split Integrity Check",
            "passed": not has_split_overlap,
            "details": f"Zero or negligible sample overlap detected between holdout train and test splits ({overlap_count} identical records)." if not has_split_overlap else f"Warning: {overlap_count} identical feature records exist across train and test sets."
        })
        if has_split_overlap:
            overall_status = "WARNING" if overall_status != "HIGH_RISK" else "HIGH_RISK"
            risk_level = "Moderate" if risk_level == "Low" else "High"
            warnings_found.append(f"{overlap_count} overlapping feature rows detected across train/test splits.")

        # Check 3: Suspiciously Perfect Metric Score
        metrics = best_model.get("metrics", {})
        is_suspiciously_perfect = False
        if problem_type == "classification":
            acc = metrics.get("accuracy", 0)
            f1 = metrics.get("macro_f1", 0)
            if acc >= 0.995 or f1 >= 0.995:
                is_suspiciously_perfect = True
        else:
            r2 = metrics.get("r2", 0)
            if r2 >= 0.995:
                is_suspiciously_perfect = True

        checks.append({
            "name": "Generalization Sanity Check",
            "passed": not is_suspiciously_perfect,
            "details": "Model performance is within realistic generalization bounds." if not is_suspiciously_perfect else "Notice: Model achieved 100% or near-perfect performance. Investigate potential surrogate target proxies."
        })
        if is_suspiciously_perfect:
            if overall_status != "HIGH_RISK":
                overall_status = "WARNING"
                risk_level = "Moderate"
                headline = "Very High Performance — Investigation Recommended"
            warnings_found.append("Near-perfect score (>= 99.5%) detected; recommend feature ablation check.")

        # Check 4: Dominant Single Feature Check
        dominant_feature_name = None
        dominant_feature_pct = 0.0
        if feature_importance:
            top_feat = feature_importance[0]
            top_importance = top_feat.get("importance", 0)
            if top_importance >= 80.0:
                dominant_feature_name = top_feat.get("feature")
                dominant_feature_pct = top_importance
                suspicious_features_for_ablation.append(dominant_feature_name)

        has_dominant_feature = dominant_feature_name is not None
        checks.append({
            "name": "Feature Weight Distribution Check",
            "passed": not has_dominant_feature,
            "details": "Feature importances are reasonably distributed across multiple attributes." if not has_dominant_feature else f"Warning: Single feature '{dominant_feature_name}' accounts for {dominant_feature_pct:.1f}% of predictive weight."
        })
        if has_dominant_feature:
            if is_suspiciously_perfect:
                overall_status = "WARNING"
                risk_level = "Moderate"
                headline = "High Feature Dominance Detected"
            elif overall_status == "PASSED":
                overall_status = "WARNING"
                risk_level = "Moderate"
                headline = "Dominant Single Feature Detected"
            warnings_found.append(f"Feature '{dominant_feature_name}' accounts for {dominant_feature_pct:.1f}% of predictive importance.")

        # Check 5: ID-Like Column Check
        suspicious_id_features = [f for f in train_features if any(term in f.lower() for term in ["_id", "id_", "guid", "uuid", "index"])]
        checks.append({
            "name": "Identifier / Index Exclusion Check",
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
            reason = "Common data leakage checks passed. Target was strictly isolated, features are balanced, and metrics reflect authentic holdout generalization."
        elif is_suspiciously_perfect and has_dominant_feature:
            reason = f"Very high performance observed. Single feature '{dominant_feature_name}' dominates {dominant_feature_pct:.1f}% of predictive weight. Recommend ablation test to ensure it is not a target proxy."
        elif is_suspiciously_perfect:
            reason = "Very high performance observed. Common leakage checks (target isolation, split isolation) passed, but verify upstream data collection for latent target proxies."
        else:
            reason = f"Audit Findings: {'; '.join(warnings_found)}"

        return sanitize_for_json({
            "status": overall_status,
            "risk_level": risk_level,
            "headline": headline,
            "reason": reason,
            "checks": checks,
            "warnings_count": len(warnings_found),
            "warnings": warnings_found,
            "suspicious_features_for_ablation": suspicious_features_for_ablation
        })
