import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from ..utils.helpers import sanitize_for_json


class ExplainabilityService:
    @staticmethod
    def extract_feature_importance(
        model_pipeline: Any,
        raw_numeric_features: List[str],
        raw_categorical_features: List[str],
        X_test: pd.DataFrame,
        y_test: pd.Series
    ) -> List[Dict[str, Any]]:
        """
        Extracts feature importance from the model pipeline and maps one-hot encoded
        features back to the original human-readable feature names.
        """
        try:
            model = model_pipeline.named_steps.get("model")
            preprocessor = model_pipeline.named_steps.get("preprocessor")

            # Try to get transformed feature names from ColumnTransformer
            feature_names = []
            if preprocessor is not None and hasattr(preprocessor, "get_feature_names_out"):
                try:
                    feature_names = list(preprocessor.get_feature_names_out())
                except Exception:
                    feature_names = []

            raw_importances = None
            if hasattr(model, "feature_importances_"):
                raw_importances = model.feature_importances_
            elif hasattr(model, "coef_"):
                coef = model.coef_
                if coef.ndim > 1:
                    raw_importances = np.mean(np.abs(coef), axis=0)
                else:
                    raw_importances = np.abs(coef)

            # Map importances back to original features
            feature_map: Dict[str, float] = {}
            for col in raw_numeric_features + raw_categorical_features:
                feature_map[col] = 0.0

            if raw_importances is not None and len(feature_names) == len(raw_importances):
                for name, imp in zip(feature_names, raw_importances):
                    matched = False
                    for original_col in raw_categorical_features + raw_numeric_features:
                        if original_col in name:
                            feature_map[original_col] = feature_map.get(original_col, 0.0) + float(imp)
                            matched = True
                            break
                    if not matched:
                        clean_name = name.split("__")[-1] if "__" in name else name
                        feature_map[clean_name] = feature_map.get(clean_name, 0.0) + float(imp)
            else:
                # Fallback: equal baseline split or heuristic
                total_cols = len(raw_numeric_features + raw_categorical_features)
                for col in raw_numeric_features + raw_categorical_features:
                    feature_map[col] = 1.0 / max(total_cols, 1)

            # Normalize to 0 - 100%
            total_sum = sum(feature_map.values())
            results = []
            for col, val in feature_map.items():
                pct = round((val / total_sum) * 100, 2) if total_sum > 0 else 0.0
                results.append({
                    "feature": col,
                    "importance": pct,
                    "raw_score": round(val, 4)
                })

            results.sort(key=lambda x: x["importance"], reverse=True)
            return sanitize_for_json(results)

        except Exception as e:
            # Fallback
            all_cols = raw_numeric_features + raw_categorical_features
            return [{"feature": col, "importance": round(100.0 / max(len(all_cols), 1), 2), "raw_score": 0.1} for col in all_cols]

    @staticmethod
    def explain_prediction(
        model_pipeline: Any,
        features_dict: Dict[str, Any],
        feature_importances: List[Dict[str, Any]],
        training_stats: Dict[str, Any],
        prediction_val: Any
    ) -> List[Dict[str, Any]]:
        """
        Explains why a specific prediction was made by computing feature attribution
        relative to the training distribution and global importance.
        """
        factors = []
        importance_lookup = {item["feature"]: item["importance"] for item in feature_importances}

        for feat_name, input_val in features_dict.items():
            imp = importance_lookup.get(feat_name, 5.0)
            col_stat = training_stats.get(feat_name, {})
            
            direction = "neutral"
            influence_desc = f"{feat_name} = {input_val}"

            if col_stat.get("mean") is not None and isinstance(input_val, (int, float)):
                mean_val = col_stat["mean"]
                std_val = max(col_stat.get("std", 1.0), 0.001)
                z_score = (input_val - mean_val) / std_val
                
                if z_score > 0.5:
                    direction = "positive"
                    influence_desc = f"Above average ({input_val} vs avg {mean_val:.1f})"
                elif z_score < -0.5:
                    direction = "negative"
                    influence_desc = f"Below average ({input_val} vs avg {mean_val:.1f})"
                else:
                    direction = "neutral"
                    influence_desc = f"Near typical average ({input_val})"
            
            factors.append({
                "feature": feat_name,
                "value": input_val,
                "importance_weight": imp,
                "direction": direction,
                "description": influence_desc
            })

        factors.sort(key=lambda x: x["importance_weight"], reverse=True)
        return sanitize_for_json(factors[:5])
