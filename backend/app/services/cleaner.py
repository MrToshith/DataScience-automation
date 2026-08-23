import pandas as pd
from typing import Dict, Any, List, Tuple
from ..utils.helpers import sanitize_for_json


class CleanerService:
    @staticmethod
    def plan_cleaning(profile: Dict[str, Any], target_column: str) -> Dict[str, Any]:
        """
        Creates a transparent cleaning plan:
        - Columns to drop (IDs, constants, >90% missing)
        - Handling duplicates
        - Imputation strategies for remaining features
        """
        columns = profile.get("columns", [])
        num_rows = profile.get("num_rows", 0)

        dropped_columns = []
        usable_features = []
        imputation_plan = {}
        encoding_plan = {}
        scaling_plan = {}

        for col in columns:
            col_name = col["name"]
            if col_name == target_column:
                continue

            # Check if should drop
            if col["is_constant"]:
                dropped_columns.append({
                    "column": col_name,
                    "reason": "Constant column (0 variance, single distinct value)",
                    "action": "drop"
                })
                continue

            if col["missing_pct"] > 85.0:
                dropped_columns.append({
                    "column": col_name,
                    "reason": f"Excessive missing values ({col['missing_pct']}%) exceeding threshold (85%)",
                    "action": "drop"
                })
                continue

            if col["is_id_candidate"]:
                dropped_columns.append({
                    "column": col_name,
                    "reason": "Identifier/key column with high uniqueness; dropping to prevent leakage/overfitting",
                    "action": "drop"
                })
                continue

            # Usable feature
            inferred_type = col["inferred_type"]
            usable_features.append(col_name)

            if inferred_type == "numeric":
                imputation_plan[col_name] = {
                    "strategy": "median",
                    "reason": "Median imputation is robust against outliers in numeric distribution",
                    "missing_count": col["missing_count"]
                }
                scaling_plan[col_name] = {
                    "strategy": "StandardScaler",
                    "reason": "Standard scaling (zero mean, unit variance) required for linear and gradient models"
                }
            elif inferred_type in ["categorical", "boolean"]:
                imputation_plan[col_name] = {
                    "strategy": "most_frequent",
                    "reason": "Mode imputation fills missing categorical labels with majority class",
                    "missing_count": col["missing_count"]
                }
                encoding_plan[col_name] = {
                    "strategy": "OneHotEncoder",
                    "reason": f"One-hot encoding for nominal categories ({col['unique_count']} unique values)",
                    "unique_count": col["unique_count"]
                }

        actions_taken = []
        if profile.get("duplicate_rows_count", 0) > 0:
            actions_taken.append(f"Removed {profile.get('duplicate_rows_count')} duplicate rows from dataset.")
        else:
            actions_taken.append("No duplicate records found.")

        if dropped_columns:
            actions_taken.append(f"Pruned {len(dropped_columns)} non-predictive column(s): {', '.join([c['column'] for c in dropped_columns])}.")
        
        num_numeric = len(scaling_plan)
        num_cat = len(encoding_plan)
        if num_numeric > 0:
            actions_taken.append(f"Configured median imputation and standard scaling for {num_numeric} numeric features.")
        if num_cat > 0:
            actions_taken.append(f"Configured mode imputation and one-hot encoding for {num_cat} categorical features.")

        return sanitize_for_json({
            "target_column": target_column,
            "dropped_columns": dropped_columns,
            "usable_features": usable_features,
            "imputation_plan": imputation_plan,
            "encoding_plan": encoding_plan,
            "scaling_plan": scaling_plan,
            "duplicate_rows_count": profile.get("duplicate_rows_count", 0),
            "actions_taken": actions_taken
        })

    @staticmethod
    def apply_initial_cleaning(df: pd.DataFrame, cleaning_plan: Dict[str, Any]) -> pd.DataFrame:
        """Applies duplicate removal and drops marked unusable columns."""
        df_clean = df.copy()
        
        # Deduplicate
        if df_clean.duplicated().any():
            df_clean = df_clean.drop_duplicates().reset_index(drop=True)

        # Drop marked columns
        cols_to_drop = [d["column"] for d in cleaning_plan.get("dropped_columns", []) if d["column"] in df_clean.columns]
        if cols_to_drop:
            df_clean = df_clean.drop(columns=cols_to_drop)

        return df_clean
