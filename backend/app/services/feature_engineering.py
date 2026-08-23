import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from ..utils.helpers import sanitize_for_json


class FeatureEngineeringService:
    @staticmethod
    def apply_feature_engineering(
        train_df: pd.DataFrame, test_df: pd.DataFrame, target_column: str
    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
        """
        Applies justified feature engineering fitted on train_df, then applied to both train_df & test_df.
        """
        train_out = train_df.copy()
        test_out = test_df.copy()
        
        transformations: List[Dict[str, Any]] = []
        
        # 1. Date/Time Decomposition
        for col in train_df.columns:
            if col == target_column:
                continue
            if train_df[col].dtype == object:
                sample = train_df[col].dropna().head(10)
                try:
                    pd.to_datetime(sample, format="mixed", errors="raise")
                    is_dt = True
                except Exception:
                    is_dt = False

                if is_dt:
                    dt_train = pd.to_datetime(train_out[col], format="mixed", errors="coerce")
                    dt_test = pd.to_datetime(test_out[col], format="mixed", errors="coerce")
                    
                    train_out[f"{col}_year"] = dt_train.dt.year.fillna(dt_train.dt.year.median())
                    train_out[f"{col}_month"] = dt_train.dt.month.fillna(1)
                    train_out[f"{col}_day"] = dt_train.dt.day.fillna(1)
                    train_out[f"{col}_dayofweek"] = dt_train.dt.dayofweek.fillna(0)
                    train_out[f"{col}_is_weekend"] = dt_train.dt.dayofweek.isin([5, 6]).astype(int)
                    
                    test_out[f"{col}_year"] = dt_test.dt.year.fillna(dt_train.dt.year.median())
                    test_out[f"{col}_month"] = dt_test.dt.month.fillna(1)
                    test_out[f"{col}_day"] = dt_test.dt.day.fillna(1)
                    test_out[f"{col}_dayofweek"] = dt_test.dt.dayofweek.fillna(0)
                    test_out[f"{col}_is_weekend"] = dt_test.dt.dayofweek.isin([5, 6]).astype(int)

                    train_out = train_out.drop(columns=[col])
                    test_out = test_out.drop(columns=[col])

                    transformations.append({
                        "type": "datetime_decomposition",
                        "feature": col,
                        "action": f"Extracted year, month, day, day of week, and weekend indicator from '{col}', then removed raw string column.",
                        "justification": "Cyclical time attributes allow models to capture seasonal and day-of-week patterns."
                    })

        # 2. Skewness Log Transformation (For non-negative numeric features with high skew)
        numeric_cols = [c for c in train_out.select_dtypes(include=[np.number]).columns if c != target_column]
        for col in numeric_cols:
            series = train_out[col].dropna()
            if len(series) > 20 and series.min() >= 0:
                skew = float(series.skew())
                if skew > 2.0:
                    train_out[f"{col}_log"] = np.log1p(train_out[col].clip(lower=0))
                    test_out[f"{col}_log"] = np.log1p(test_out[col].clip(lower=0))
                    transformations.append({
                        "type": "skewness_log_transform",
                        "feature": col,
                        "action": f"Created log1p transformed feature '{col}_log' (Original Skewness: {skew:.2f}).",
                        "justification": "Heavy right-tail skewness compressed to stabilize variance and improve linear/gradient model convergence."
                    })

        # 3. Rare Category Grouping
        cat_cols = [c for c in train_out.select_dtypes(include=["object", "category"]).columns if c != target_column]
        for col in cat_cols:
            freq = train_out[col].value_counts(normalize=True)
            rare_classes = freq[freq < 0.02].index.tolist()
            if len(rare_classes) >= 3 and len(freq) > 6:
                train_out[col] = train_out[col].apply(lambda x: "Other" if x in rare_classes else x)
                test_out[col] = test_out[col].apply(lambda x: "Other" if x in rare_classes else x)
                transformations.append({
                    "type": "rare_category_grouping",
                    "feature": col,
                    "action": f"Grouped {len(rare_classes)} rare categories (<2% frequency) into 'Other' bucket.",
                    "justification": "Reduces cardinality and prevents one-hot dimension explosion / overfitting on noise."
                })

        # 4. Redundant / Extreme Collinearity Removal
        num_after = [c for c in train_out.select_dtypes(include=[np.number]).columns if c != target_column]
        if len(num_after) >= 2:
            corr = train_out[num_after].corr().abs()
            dropped_collinear = set()
            for i in range(len(num_after)):
                for j in range(i + 1, len(num_after)):
                    c1, c2 = num_after[i], num_after[j]
                    if c1 not in dropped_collinear and c2 not in dropped_collinear:
                        if corr.loc[c1, c2] > 0.98:
                            dropped_collinear.add(c2)
                            transformations.append({
                                "type": "collinear_pruning",
                                "feature": c2,
                                "action": f"Removed redundant feature '{c2}' (correlation = {corr.loc[c1, c2]:.3f} with '{c1}').",
                                "justification": "Extreme collinearity (>0.98) introduces variance instability in model coefficients."
                            })
            if dropped_collinear:
                train_out = train_out.drop(columns=list(dropped_collinear))
                test_out = test_out.drop(columns=list(dropped_collinear))

        summary_msg = ""
        if transformations:
            summary_msg = f"Applied {len(transformations)} justified feature transformation(s)."
        else:
            summary_msg = "No additional feature engineering was justified by the dataset."

        return train_out, test_out, sanitize_for_json({
            "total_transformations": len(transformations),
            "transformations": transformations,
            "summary": summary_msg,
            "engineered_features_count": len(transformations)
        })
