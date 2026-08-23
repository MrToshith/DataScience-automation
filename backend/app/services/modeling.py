import time
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

# Classification Models
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.dummy import DummyClassifier

# Regression Models
from sklearn.linear_model import Ridge, LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.dummy import DummyRegressor

# Metrics
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix,
    mean_absolute_error, mean_squared_error, r2_score
)

from .explainability import ExplainabilityService
from ..utils.helpers import sanitize_for_json, MODELS_DIR


class ModelingService:
    @staticmethod
    def train_and_evaluate(
        df_train: pd.DataFrame,
        df_test: pd.DataFrame,
        target_column: str,
        problem_type: str,
        run_id: str,
        excluded_features: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Trains baseline and multiple candidate models on holdout splits.
        Supports controlled feature exclusion for ablation experiments.
        """
        excluded = set(excluded_features or [])

        # Separate X and y
        drop_cols = [target_column] + [c for c in df_train.columns if c in excluded]
        X_train = df_train.drop(columns=[c for c in drop_cols if c in df_train.columns])
        y_train = df_train[target_column]
        X_test = df_test.drop(columns=[c for c in drop_cols if c in df_test.columns])
        y_test = df_test[target_column]

        if X_train.shape[1] == 0:
            raise ValueError("No usable features remain after feature exclusions.")

        # Identify feature types
        numeric_features = X_train.select_dtypes(include=[np.number]).columns.tolist()
        categorical_features = X_train.select_dtypes(include=["object", "category", "bool"]).columns.tolist()

        # Build ColumnTransformer (fitted strictly on training data!)
        transformers = []
        if numeric_features:
            num_pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler())
            ])
            transformers.append(("num", num_pipe, numeric_features))

        if categorical_features:
            cat_pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
            ])
            transformers.append(("cat", cat_pipe, categorical_features))

        preprocessor = ColumnTransformer(transformers=transformers, remainder="drop")

        if problem_type == "classification":
            return ModelingService._run_classification(
                preprocessor, X_train, y_train, X_test, y_test, numeric_features, categorical_features, run_id, excluded_features
            )
        else:
            return ModelingService._run_regression(
                preprocessor, X_train, y_train, X_test, y_test, numeric_features, categorical_features, run_id, excluded_features
            )

    @staticmethod
    def _run_classification(
        preprocessor: ColumnTransformer,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        numeric_features: List[str],
        categorical_features: List[str],
        run_id: str,
        excluded_features: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        classes = list(np.unique(y_train))
        num_classes = len(classes)

        # Baseline: True majority class determination
        majority_class = y_train.value_counts().idxmax()
        majority_count = (y_test == majority_class).sum()
        baseline_acc = float(accuracy_score(y_test, [majority_class] * len(y_test)))
        baseline_f1 = float(f1_score(y_test, [majority_class] * len(y_test), average="macro", zero_division=0))

        baseline_info = {
            "strategy": f"Most Frequent Class Baseline ('{majority_class}')",
            "majority_class": str(majority_class),
            "metric": "Accuracy",
            "score": round(baseline_acc, 4),
            "macro_f1": round(baseline_f1, 4),
            "description": f"Always predicts majority class '{majority_class}'."
        }

        # Candidate Models
        candidate_models = [
            ("Logistic Regression", LogisticRegression(max_iter=1000, random_state=42)),
            ("Decision Tree", DecisionTreeClassifier(max_depth=6, random_state=42)),
            ("Random Forest", RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)),
            ("Gradient Boosting", GradientBoostingClassifier(n_estimators=100, random_state=42))
        ]

        model_results = []
        best_pipeline = None
        best_model_data = None
        best_score = -1.0

        for name, clf in candidate_models:
            start_t = time.time()
            pipe = Pipeline([
                ("preprocessor", preprocessor),
                ("model", clf)
            ])
            pipe.fit(X_train, y_train)
            train_time_ms = round((time.time() - start_t) * 1000, 1)

            preds = pipe.predict(X_test)
            acc = float(accuracy_score(y_test, preds))
            prec = float(precision_score(y_test, preds, average="macro", zero_division=0))
            rec = float(recall_score(y_test, preds, average="macro", zero_division=0))
            f1 = float(f1_score(y_test, preds, average="macro", zero_division=0))

            roc_auc = None
            if hasattr(pipe, "predict_proba"):
                try:
                    probs = pipe.predict_proba(X_test)
                    if num_classes == 2:
                        roc_auc = float(roc_auc_score(y_test, probs[:, 1]))
                    else:
                        roc_auc = float(roc_auc_score(y_test, probs, multi_class="ovr"))
                except Exception:
                    roc_auc = None

            # Confusion matrix
            cm = confusion_matrix(y_test, preds, labels=classes)

            res_dict = {
                "model_name": name,
                "train_time_ms": train_time_ms,
                "metrics": {
                    "accuracy": round(acc, 4),
                    "macro_f1": round(f1, 4),
                    "precision": round(prec, 4),
                    "recall": round(rec, 4),
                    "roc_auc": round(roc_auc, 4) if roc_auc is not None else None
                },
                "confusion_matrix": {
                    "labels": [str(c) for c in classes],
                    "matrix": cm.tolist()
                }
            }
            model_results.append(res_dict)

            # Primary ranking metric: Macro F1
            if f1 > best_score:
                best_score = f1
                best_pipeline = pipe
                best_model_data = res_dict

        # Improvement over baseline
        best_acc = best_model_data["metrics"]["accuracy"]
        improvement_pp = round((best_acc - baseline_acc) * 100, 2)

        # Honest baseline delta interpretation
        if baseline_acc >= 0.90 and improvement_pp < 1.0:
            baseline_interp = f"The champion model provides a small +{improvement_pp} percentage points improvement over the naive majority baseline ({baseline_acc*100:.1f}%). Macro F1 ({best_model_data['metrics']['macro_f1']}) serves as the primary metric for assessing balanced minority class discrimination."
        else:
            baseline_interp = f"The champion model demonstrates a +{improvement_pp} percentage points accuracy gain over the naive majority baseline ({baseline_acc*100:.1f}%)."

        # Feature Importance
        feature_importance = ExplainabilityService.extract_feature_importance(
            best_pipeline, numeric_features, categorical_features, X_test, y_test
        )

        # Persist winning pipeline
        model_path = MODELS_DIR / f"{run_id}.joblib"
        joblib.dump(best_pipeline, model_path)

        return sanitize_for_json({
            "problem_type": "classification",
            "baseline": baseline_info,
            "models": model_results,
            "best_model": best_model_data,
            "improvement_percentage_points": improvement_pp,
            "baseline_interpretation": baseline_interp,
            "feature_importance": feature_importance,
            "excluded_features": excluded_features or [],
            "training_features": {
                "numeric": numeric_features,
                "categorical": categorical_features,
                "all": numeric_features + categorical_features
            },
            "classes": [str(c) for c in classes]
        })

    @staticmethod
    def _run_regression(
        preprocessor: ColumnTransformer,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        numeric_features: List[str],
        categorical_features: List[str],
        run_id: str,
        excluded_features: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        # Baseline
        dummy = Pipeline([
            ("preprocessor", preprocessor),
            ("model", DummyRegressor(strategy="mean"))
        ])
        dummy.fit(X_train, y_train)
        dummy_preds = dummy.predict(X_test)
        baseline_mae = float(mean_absolute_error(y_test, dummy_preds))
        baseline_rmse = float(np.sqrt(mean_squared_error(y_test, dummy_preds)))
        baseline_r2 = float(r2_score(y_test, dummy_preds))

        baseline_info = {
            "strategy": "Mean Value Regressor Baseline",
            "metric": "RMSE",
            "score": round(baseline_rmse, 4),
            "mae": round(baseline_mae, 4),
            "r2": round(baseline_r2, 4),
            "description": f"Always predicts overall target mean ({float(y_train.mean()):.2f})."
        }

        # Candidate Models
        candidate_models = [
            ("Ridge Regression", Ridge(alpha=1.0, random_state=42)),
            ("Decision Tree Regressor", DecisionTreeRegressor(max_depth=6, random_state=42)),
            ("Random Forest Regressor", RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)),
            ("Gradient Boosting Regressor", GradientBoostingRegressor(n_estimators=100, random_state=42))
        ]

        model_results = []
        best_pipeline = None
        best_model_data = None
        best_score = float("inf")

        for name, reg in candidate_models:
            start_t = time.time()
            pipe = Pipeline([
                ("preprocessor", preprocessor),
                ("model", reg)
            ])
            pipe.fit(X_train, y_train)
            train_time_ms = round((time.time() - start_t) * 1000, 1)

            preds = pipe.predict(X_test)
            mae = float(mean_absolute_error(y_test, preds))
            rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
            r2 = float(r2_score(y_test, preds))

            # Calculate residuals
            residuals = (y_test - preds).values
            residual_mean = float(np.mean(residuals))
            residual_std = float(np.std(residuals))

            res_dict = {
                "model_name": name,
                "train_time_ms": train_time_ms,
                "metrics": {
                    "rmse": round(rmse, 4),
                    "mae": round(mae, 4),
                    "r2": round(r2, 4),
                    "residual_mean": round(residual_mean, 2),
                    "residual_std": round(residual_std, 2)
                }
            }
            model_results.append(res_dict)

            # Ranking metric: RMSE (lower is better)
            if rmse < best_score:
                best_score = rmse
                best_pipeline = pipe
                best_model_data = res_dict

        # Error reduction vs baseline
        error_reduction_pct = round(((baseline_rmse - best_model_data["metrics"]["rmse"]) / max(baseline_rmse, 0.0001)) * 100, 2)
        baseline_interp = f"The champion model reduces prediction error by {error_reduction_pct}% relative to the baseline mean regressor (RMSE: {best_model_data['metrics']['rmse']} vs {baseline_rmse:.2f})."

        # Feature Importance
        feature_importance = ExplainabilityService.extract_feature_importance(
            best_pipeline, numeric_features, categorical_features, X_test, y_test
        )

        # Persist winning pipeline
        model_path = MODELS_DIR / f"{run_id}.joblib"
        joblib.dump(best_pipeline, model_path)

        return sanitize_for_json({
            "problem_type": "regression",
            "baseline": baseline_info,
            "models": model_results,
            "best_model": best_model_data,
            "error_reduction_percentage": error_reduction_pct,
            "baseline_interpretation": baseline_interp,
            "feature_importance": feature_importance,
            "excluded_features": excluded_features or [],
            "training_features": {
                "numeric": numeric_features,
                "categorical": categorical_features,
                "all": numeric_features + categorical_features
            }
        })
