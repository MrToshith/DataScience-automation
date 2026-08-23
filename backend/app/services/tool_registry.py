import time
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from sklearn.model_selection import train_test_split

from .profiler import ProfilerService
from .cleaner import CleanerService
from .eda import EDAService
from .feature_engineering import FeatureEngineeringService
from .modeling import ModelingService
from .leakage import LeakageCheckerService
from .explainability import ExplainabilityService
from .report import ReportService
from ..utils.helpers import sanitize_for_json


class ToolRegistry:
    @staticmethod
    def execute_tool(
        action_name: str,
        arguments: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], str]:
        """
        Executes a constrained safe data science tool in Python.
        Returns: (result_dict, human_readable_finding_summary)
        """
        action = action_name.lower().strip()

        # 1. Profile Dataset
        if action == "profile_dataset":
            df_raw = context["df_raw"]
            profile = ProfilerService.profile_dataframe(
                df_raw,
                dataset_id=context.get("dataset_id", "dataset"),
                filename=context.get("filename", "data.csv")
            )
            summary = f"Inspected dataset: {profile['num_rows']:,} rows, {profile['num_cols']} columns, {profile['missing_cells_pct']}% missing data."
            return {"profile": profile}, summary

        # 2. Frame Task
        elif action == "frame_task":
            profile = context.get("profile") or ProfilerService.profile_dataframe(context["df_raw"])
            target = arguments.get("target_column") or context.get("user_target") or profile.get("detected_target")
            p_type = arguments.get("problem_type") or context.get("user_problem_type") or profile.get("detected_problem_type") or "classification"

            if target not in context["df_raw"].columns:
                target = context["df_raw"].columns[-1]

            summary = f"Task framed as {p_type} targeting '{target}'."
            return {
                "task": {
                    "target_column": target,
                    "problem_type": p_type,
                    "primary_metric": "Macro F1" if p_type == "classification" else "RMSE"
                }
            }, summary

        # 3. Prepare Data (Sanitize & Split)
        elif action == "prepare_data":
            df_raw = context["df_raw"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]
            profile = context.get("profile") or ProfilerService.profile_dataframe(df_raw)

            cleaning_plan = CleanerService.plan_cleaning(profile, target)
            df_clean = CleanerService.apply_initial_cleaning(df_raw, cleaning_plan)
            df_clean = df_clean.dropna(subset=[target]).reset_index(drop=True)

            y = df_clean[target]
            can_stratify = False
            if p_type == "classification":
                val_counts = y.value_counts()
                if (val_counts >= 2).all() and len(val_counts) < len(y) * 0.5:
                    can_stratify = True

            train_df, test_df = train_test_split(
                df_clean, test_size=0.20, random_state=42, stratify=y if can_stratify else None
            )
            train_df = train_df.reset_index(drop=True)
            test_df = test_df.reset_index(drop=True)

            pruned_count = len(cleaning_plan.get("dropped_columns", []))
            summary = f"Sanitized dataset: removed {profile['duplicate_rows_count']} duplicates, pruned {pruned_count} non-predictive column(s), established holdout splits (Train: {len(train_df):,}, Test: {len(test_df):,})."
            return {
                "cleaning": cleaning_plan,
                "df_clean": df_clean,
                "train_df": train_df,
                "test_df": test_df
            }, summary

        # 4. Inspect Target Balance
        elif action == "inspect_target_balance":
            train_df = context["train_df"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]

            y = train_df[target]
            if p_type == "classification":
                counts = y.value_counts()
                total = len(y)
                maj_class = counts.index[0]
                maj_pct = round((counts.iloc[0] / total) * 100, 1)
                is_imbalanced = (counts.iloc[0] / max(counts.iloc[-1], 1)) > 3.0
                summary = f"Class balance inspected: majority class '{maj_class}' represents {maj_pct}% ({counts.iloc[0]}/{total}). Imbalance: {'Yes (Prioritizing Macro F1)' if is_imbalanced else 'No (Balanced)'}."
                return {"target_balance": {"counts": counts.to_dict(), "majority_pct": maj_pct, "is_imbalanced": is_imbalanced}}, summary
            else:
                skew = float(y.skew()) if len(y) > 2 else 0.0
                summary = f"Continuous target distribution inspected: Mean={y.mean():.2f}, Std={y.std():.2f}, Skewness={skew:.2f}."
                return {"target_balance": {"skewness": round(skew, 2), "mean": round(float(y.mean()), 2)}}, summary

        # 5. Explore Patterns (EDA)
        elif action == "explore_patterns":
            df_clean = context["df_clean"] if context.get("df_clean") is not None else context["train_df"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]

            eda_data = EDAService.generate_eda(df_clean, target, p_type)
            top_corr = eda_data.get("top_correlations", [])
            corr_str = f"Strongest correlation: {top_corr[0]['feature_1']} vs {top_corr[0]['feature_2']} (r={top_corr[0]['correlation']})" if top_corr else "Correlations calculated."
            summary = f"Computed exploratory patterns across {len(eda_data.get('correlation_matrix', {}).get('columns', []))} dimensions. {corr_str}."
            return {"eda": eda_data}, summary

        # 6. Inspect Feature Risk
        elif action == "inspect_feature_risk":
            train_df = context["train_df"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]

            risks = []
            num_cols = [c for c in train_df.select_dtypes(include=[np.number]).columns if c != target]
            for col in num_cols:
                sub = train_df[[col, target]].dropna()
                if len(sub) > 5 and sub[col].std() > 0:
                    if p_type == "regression":
                        r = abs(float(sub[col].corr(sub[target])))
                        if r > 0.90:
                            risks.append(f"'{col}' has extremely high correlation with target (r={r:.2f}), possible proxy variable.")
                    else:
                        # Group separation
                        try:
                            means = sub.groupby(target)[col].mean()
                            stds = sub.groupby(target)[col].std().fillna(1.0)
                            diff = abs(means.iloc[0] - means.iloc[-1]) / max(stds.mean(), 1e-4)
                            if diff > 6.0:
                                risks.append(f"'{col}' displays near-perfect separation across target classes, possible target proxy variable.")
                        except Exception:
                            pass

            summary = f"Feature risk audit: {len(risks)} suspicious proxy candidate(s) found ({'; '.join(risks) if risks else 'None detected'})."
            return {"feature_risks": risks}, summary

        # 7. Improve Features (Feature Engineering)
        elif action == "improve_features":
            train_df = context["train_df"]
            test_df = context["test_df"]
            target = context["task"]["target_column"]

            train_fe, test_fe, fe_summary = FeatureEngineeringService.apply_feature_engineering(train_df, test_df, target)
            summary = fe_summary.get("summary", "Feature transformations evaluated and fitted.")
            return {
                "train_fe": train_fe,
                "test_fe": test_fe,
                "feature_engineering": fe_summary
            }, summary

        # 8. Train Models
        elif action == "train_models":
            train_data = context.get("train_fe") if context.get("train_fe") is not None else context["train_df"]
            test_data = context.get("test_fe") if context.get("test_fe") is not None else context["test_df"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]
            run_id = context.get("run_id", "run_test")
            excluded = context.get("excluded_features", [])

            model_results = ModelingService.train_and_evaluate(
                train_data, test_data, target, p_type, run_id, excluded_features=excluded
            )
            best_m = model_results["best_model"]
            metric_val = best_m["metrics"]["macro_f1"] if p_type == "classification" else best_m["metrics"]["rmse"]
            summary = f"Benchmarked 4 algorithms + baseline. Winner: {best_m['model_name']} ({'Macro F1' if p_type == 'classification' else 'RMSE'}: {metric_val})."
            return {"models": model_results}, summary

        # 9. Inspect Model Result
        elif action == "inspect_model_result":
            models = context.get("models", {})
            best_m = models.get("best_model", {})
            baseline = models.get("baseline", {})
            p_type = context["task"]["problem_type"]

            if p_type == "classification":
                acc = best_m.get("metrics", {}).get("accuracy", 0)
                f1 = best_m.get("metrics", {}).get("macro_f1", 0)
                is_near_perfect = acc >= 0.995 or f1 >= 0.995
                summary = f"Result Inspection: Winner {best_m.get('model_name')} achieved Macro F1={f1}, Accuracy={acc*100:.1f}%. Near-perfect score: {'YES (Investigation recommended)' if is_near_perfect else 'NO'}."
                return {"inspection": {"near_perfect": is_near_perfect, "macro_f1": f1, "accuracy": acc}}, summary
            else:
                r2 = best_m.get("metrics", {}).get("r2", 0)
                rmse = best_m.get("metrics", {}).get("rmse", 0)
                is_near_perfect = r2 >= 0.995
                summary = f"Result Inspection: Winner {best_m.get('model_name')} achieved R²={r2}, RMSE={rmse}."
                return {"inspection": {"near_perfect": is_near_perfect, "r2": r2, "rmse": rmse}}, summary

        # 10. Audit Reliability
        elif action == "audit_reliability":
            models = context["models"]
            train_data = context.get("train_fe") if context.get("train_fe") is not None else context["train_df"]
            test_data = context.get("test_fe") if context.get("test_fe") is not None else context["test_df"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]

            train_features = [c for c in train_data.columns if c != target and c not in context.get("excluded_features", [])]
            leakage_results = LeakageCheckerService.inspect_leakage(
                train_features=train_features,
                target_column=target,
                problem_type=p_type,
                best_model=models.get("best_model", {}),
                feature_importance=models.get("feature_importance", []),
                train_df=train_data,
                test_df=test_data
            )
            summary = f"Reliability audit: {leakage_results['status']} ({leakage_results['headline']}). {leakage_results['reason']}"
            return {"leakage": leakage_results}, summary

        # 11. Ablate Suspicious Feature (Retrain without suspected proxy feature)
        elif action == "ablate_suspicious_feature":
            feature_to_ablate = arguments.get("feature_name")
            if not feature_to_ablate:
                # Pick top dominant feature from leakage results
                leakage = context.get("leakage", {})
                sus = leakage.get("suspicious_features_for_ablation", [])
                if sus:
                    feature_to_ablate = sus[0]
                elif context.get("models", {}).get("feature_importance"):
                    feature_to_ablate = context["models"]["feature_importance"][0]["feature"]

            if not feature_to_ablate:
                return {}, "No feature identified for ablation experiment."

            current_excluded = list(context.get("excluded_features", []))
            if feature_to_ablate not in current_excluded:
                current_excluded.append(feature_to_ablate)

            train_data = context.get("train_fe") if context.get("train_fe") is not None else context["train_df"]
            test_data = context.get("test_fe") if context.get("test_fe") is not None else context["test_df"]
            target = context["task"]["target_column"]
            p_type = context["task"]["problem_type"]
            run_id = f"{context.get('run_id', 'run')}_ablation"

            ablated_model_results = ModelingService.train_and_evaluate(
                train_data, test_data, target, p_type, run_id, excluded_features=current_excluded
            )

            # Re-audit
            train_features = [c for c in train_data.columns if c != target and c not in current_excluded]
            ablated_leakage = LeakageCheckerService.inspect_leakage(
                train_features=train_features,
                target_column=target,
                problem_type=p_type,
                best_model=ablated_model_results.get("best_model", {}),
                feature_importance=ablated_model_results.get("feature_importance", []),
                train_df=train_data,
                test_df=test_data
            )

            best_ablated = ablated_model_results["best_model"]
            metric_val = best_ablated["metrics"]["macro_f1"] if p_type == "classification" else best_ablated["metrics"]["rmse"]
            summary = f"Ablation experiment: retrained models without suspected proxy '{feature_to_ablate}'. Post-ablation winner: {best_ablated['model_name']} ({'Macro F1' if p_type == 'classification' else 'RMSE'}: {metric_val}). Reliability: {ablated_leakage['status']}."

            return {
                "excluded_features": current_excluded,
                "models": ablated_model_results,
                "leakage": ablated_leakage,
                "ablation_history": {
                    "ablated_feature": feature_to_ablate,
                    "post_ablation_model": best_ablated["model_name"],
                    "post_ablation_score": metric_val
                }
            }, summary

        # 12. Explain Winner
        elif action == "explain_winner":
            train_data = context.get("train_fe") if context.get("train_fe") is not None else context["train_df"]
            target = context["task"]["target_column"]
            models = context["models"]

            schema, stats = ToolRegistry._build_prediction_schema(train_data, target, context.get("excluded_features", []))
            explainability = {
                "top_features": models.get("feature_importance", []),
                "training_features_schema": schema,
                "training_stats": stats
            }
            top_feat_name = models.get("feature_importance", [{}])[0].get("feature", "N/A")
            summary = f"Synthesized prediction schema across {len(schema)} features. Top predictive driver: '{top_feat_name}'."
            return {"explainability": explainability}, summary

        # 13. Build Report
        elif action == "build_report":
            run_data = context.get("run_data") or ToolRegistry._assemble_run_data(context)
            report_data = ReportService.generate_report(run_data)
            summary = "Compiled comprehensive executive summary, reliability conclusions, and strategic recommendations."
            return {"report": report_data}, summary

        # 14. Finish
        elif action == "finish":
            summary = "All data science lifecycle stages, audits, and deliverables successfully completed."
            return {"finished": True}, summary

        else:
            return {}, f"Unrecognized action '{action_name}'."

    @staticmethod
    def _build_prediction_schema(train_df: pd.DataFrame, target: str, excluded: List[str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        training_features_schema = []
        training_stats = {}
        for col in train_df.columns:
            if col == target or col in excluded:
                continue
            series = train_df[col].dropna()
            is_num = pd.api.types.is_numeric_dtype(series)
            if is_num:
                min_v = float(series.min()) if len(series) > 0 else 0.0
                max_v = float(series.max()) if len(series) > 0 else 100.0
                mean_v = float(series.mean()) if len(series) > 0 else 50.0
                std_v = float(series.std()) if len(series) > 1 else 1.0
                step_v = 1 if series.dtype in [np.int64, int] else round((max_v - min_v) / 100.0, 2) or 0.1

                training_stats[col] = {"mean": mean_v, "std": std_v, "min": min_v, "max": max_v}
                training_features_schema.append({
                    "name": col,
                    "type": "numeric",
                    "min": min_v,
                    "max": max_v,
                    "default": round(mean_v, 2),
                    "step": max(step_v, 0.01)
                })
            else:
                top_cats = [str(x) for x in series.unique() if pd.notna(x)][:20]
                default_cat = str(series.mode().iloc[0]) if len(series) > 0 else (top_cats[0] if top_cats else "Standard")
                training_stats[col] = {"categories": top_cats, "mode": default_cat}
                training_features_schema.append({
                    "name": col,
                    "type": "categorical",
                    "options": top_cats,
                    "default": default_cat
                })
        return training_features_schema, training_stats

    @staticmethod
    def _assemble_run_data(context: Dict[str, Any]) -> Dict[str, Any]:
        profile = context.get("profile", {})
        task = context.get("task", {})
        return {
            "run_id": context.get("run_id", "run_preview"),
            "dataset_id": context.get("dataset_id", "dataset"),
            "run_mode": context.get("run_mode", "agentic"),
            "agent_model": context.get("agent_model", "llama3.1:8b"),
            "dataset": {
                "dataset_id": context.get("dataset_id", "dataset"),
                "filename": context.get("filename", "data.csv"),
                "num_rows": profile.get("num_rows", 0),
                "num_cols": profile.get("num_cols", 0),
                "missing_cells_pct": profile.get("missing_cells_pct", 0),
                "total_missing_cells": profile.get("total_missing_cells", 0),
                "duplicate_rows_count": profile.get("duplicate_rows_count", 0),
                "duplicate_rows_pct": profile.get("duplicate_rows_pct", 0),
                "columns": profile.get("columns", []),
                "sample_data": profile.get("sample_data", [])
            },
            "analysis": {
                "target_column": task.get("target_column", "Target"),
                "problem_type": task.get("problem_type", "classification"),
                "explanation": f"Framed as {task.get('problem_type')} task targeting '{task.get('target_column')}'."
            },
            "cleaning": context.get("cleaning", {}),
            "eda": context.get("eda", {}),
            "feature_engineering": context.get("feature_engineering", {}),
            "models": context.get("models", {}),
            "leakage": context.get("leakage", {}),
            "explainability": context.get("explainability", {})
        }
