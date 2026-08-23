import numpy as np
import pandas as pd
from typing import Dict, Any, List
from ..utils.helpers import sanitize_for_json


class EDAService:
    @staticmethod
    def generate_eda(df: pd.DataFrame, target_column: str, problem_type: str) -> Dict[str, Any]:
        """
        Computes accurate, chart-ready, task-relevant data for the frontend:
        1. Target distribution
        2. Relevance-ranked Numeric distributions
        3. Correlation matrix & top correlations
        4. Feature vs Target relationships
        5. Key findings
        """
        findings: List[str] = []
        clean_df = df.dropna(subset=[target_column]).copy()
        
        # 1. Target Distribution
        target_series = clean_df[target_column]
        target_dist = EDAService._compute_target_dist(target_series, problem_type, findings, target_column)

        # 2. Rank Numeric Features by Target Association
        numeric_cols = clean_df.select_dtypes(include=[np.number]).columns.tolist()
        numeric_features = [c for c in numeric_cols if c != target_column]
        
        ranked_numeric = EDAService._rank_numeric_features(clean_df, numeric_features, target_column, problem_type)

        # 3. Correlation Matrix (Top relevant columns)
        corr_cols = ([target_column] if target_column in numeric_cols else []) + ranked_numeric[:8]
        corr_data, top_correlations = EDAService._compute_correlations(clean_df, corr_cols, target_column, problem_type, findings)

        # 4. Numeric Distributions (Top 4 most relevant)
        numeric_distributions = EDAService._compute_numeric_distributions(clean_df, ranked_numeric[:4], findings)

        # 5. Feature vs Target Relationships
        feature_vs_target = EDAService._compute_feature_vs_target(clean_df, target_column, problem_type, ranked_numeric, findings)

        return sanitize_for_json({
            "target_column": target_column,
            "problem_type": problem_type,
            "target_distribution": target_dist,
            "correlation_matrix": corr_data,
            "top_correlations": top_correlations,
            "numeric_distributions": numeric_distributions,
            "feature_vs_target": feature_vs_target,
            "findings": findings[:5]
        })

    @staticmethod
    def _rank_numeric_features(df: pd.DataFrame, numeric_features: List[str], target_column: str, problem_type: str) -> List[str]:
        """Ranks numeric features by their statistical association with the target."""
        if not numeric_features:
            return []

        scores = []
        for col in numeric_features:
            sub = df[[col, target_column]].dropna()
            if len(sub) < 5:
                scores.append((col, 0.0))
                continue

            if problem_type == "regression":
                corr = abs(float(sub[col].corr(sub[target_column]))) if sub[col].std() > 0 and sub[target_column].std() > 0 else 0.0
                scores.append((col, corr if not np.isnan(corr) else 0.0))
            else:
                # Classification: compute between-group variance vs within-group variance
                try:
                    grouped = sub.groupby(target_column)[col].mean()
                    overall_mean = sub[col].mean()
                    between_var = float(grouped.var()) if len(grouped) > 1 else 0.0
                    std = float(sub[col].std())
                    ratio = (between_var / (std + 1e-5)) if std > 0 else 0.0
                    scores.append((col, ratio))
                except Exception:
                    scores.append((col, 0.0))

        scores.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in scores]

    @staticmethod
    def _compute_target_dist(target_series: pd.Series, problem_type: str, findings: List[str], target_name: str) -> Dict[str, Any]:
        if problem_type == "classification":
            counts = target_series.value_counts()
            total = len(target_series)
            data = []
            for val, count in counts.items():
                pct = round((count / total) * 100, 2)
                data.append({"category": str(val), "count": int(count), "percentage": pct})
            
            # Check class balance
            if len(counts) >= 2:
                max_ratio = counts.iloc[0] / max(counts.iloc[-1], 1)
                if max_ratio > 3.0:
                    findings.append(f"Target '{target_name}' exhibits significant class imbalance (majority class '{counts.index[0]}' accounts for {round((counts.iloc[0]/total)*100, 1)}% of samples).")
                else:
                    findings.append(f"Target '{target_name}' is relatively well-balanced across {len(counts)} distinct classes.")
            
            return {
                "type": "classification",
                "classes": data,
                "num_classes": len(counts)
            }
        else:
            # Regression
            clean_num = pd.to_numeric(target_series, errors="coerce").dropna()
            hist, bin_edges = np.histogram(clean_num, bins=12)
            bins = []
            for i in range(len(hist)):
                bin_label = f"{bin_edges[i]:.1f}-{bin_edges[i+1]:.1f}"
                bins.append({
                    "bin_label": bin_label,
                    "bin_start": round(float(bin_edges[i]), 2),
                    "bin_end": round(float(bin_edges[i+1]), 2),
                    "count": int(hist[i])
                })
            
            mean_val = float(clean_num.mean())
            median_val = float(clean_num.median())
            std_val = float(clean_num.std()) if len(clean_num) > 1 else 0.0
            skew_val = float(clean_num.skew()) if len(clean_num) > 2 else 0.0

            findings.append(f"Target '{target_name}' continuous distribution exhibits Mean={mean_val:.2f}, Median={median_val:.2f}, and Skewness={skew_val:.2f}.")

            return {
                "type": "regression",
                "bins": bins,
                "stats": {
                    "mean": round(mean_val, 2),
                    "median": round(median_val, 2),
                    "std": round(std_val, 2),
                    "min": round(float(clean_num.min()), 2),
                    "max": round(float(clean_num.max()), 2),
                    "skewness": round(skew_val, 2)
                }
            }

    @staticmethod
    def _compute_correlations(df: pd.DataFrame, cols: List[str], target_column: str, problem_type: str, findings: List[str]):
        if len(cols) < 2:
            return {"columns": [], "matrix": []}, []

        sub_df = df[cols].dropna()
        if len(sub_df) < 5:
            return {"columns": [], "matrix": []}, []

        corr = sub_df.corr().fillna(0)
        
        matrix = []
        for i, row_col in enumerate(cols):
            row_data = {"feature": row_col}
            for j, col_name in enumerate(cols):
                row_data[col_name] = round(float(corr.iloc[i, j]), 3)
            matrix.append(row_data)

        # Top correlated pairs
        pairs = []
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                c1, c2 = cols[i], cols[j]
                val = float(corr.loc[c1, c2])
                pairs.append({"feature_1": c1, "feature_2": c2, "correlation": round(val, 3), "abs_corr": abs(val)})

        pairs.sort(key=lambda x: x["abs_corr"], reverse=True)
        top_pairs = pairs[:5]

        if top_pairs and top_pairs[0]["abs_corr"] > 0.65:
            p = top_pairs[0]
            findings.append(f"Strong collinearity detected between '{p['feature_1']}' and '{p['feature_2']}' (r = {p['correlation']}).")

        if problem_type == "regression" and target_column in cols:
            target_corrs = corr[target_column].drop(labels=[target_column], errors="ignore")
            if len(target_corrs) > 0:
                best_corr_feat = target_corrs.abs().idxmax()
                best_val = round(float(target_corrs[best_corr_feat]), 3)
                findings.append(f"Feature '{best_corr_feat}' has the strongest linear association with '{target_column}' (r = {best_val}).")

        return {"columns": cols, "matrix": matrix}, top_pairs

    @staticmethod
    def _compute_numeric_distributions(df: pd.DataFrame, numeric_features: List[str], findings: List[str]) -> List[Dict[str, Any]]:
        results = []
        for col in numeric_features:
            series = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(series) < 5:
                continue
            hist, bin_edges = np.histogram(series, bins=10)
            bins = []
            for i in range(len(hist)):
                bins.append({
                    "bin_label": f"{bin_edges[i]:.1f}-{bin_edges[i+1]:.1f}",
                    "count": int(hist[i])
                })
            skew = float(series.skew()) if len(series) > 2 else 0.0
            if abs(skew) > 1.8:
                findings.append(f"Feature '{col}' exhibits pronounced skewness ({skew:.2f}) requiring transformation consideration.")

            results.append({
                "feature": col,
                "bins": bins,
                "mean": round(float(series.mean()), 2),
                "median": round(float(series.median()), 2),
                "std": round(float(series.std()), 2) if len(series) > 1 else 0.0,
                "skewness": round(skew, 2)
            })
        return results

    @staticmethod
    def _compute_feature_vs_target(
        df: pd.DataFrame, target_column: str, problem_type: str, numeric_features: List[str], findings: List[str]
    ) -> Dict[str, Any]:
        result: Dict[str, Any] = {}
        clean_df = df.dropna(subset=[target_column])

        if problem_type == "classification":
            # For top 3 ranked numeric features, compute mean and median per class
            num_breakdown = []
            for col in numeric_features[:3]:
                grouped = clean_df.groupby(target_column)[col].agg(["mean", "median", "std"]).reset_index()
                class_points = []
                for _, row in grouped.iterrows():
                    class_points.append({
                        "class": str(row[target_column]),
                        "mean": round(float(row["mean"]), 2),
                        "median": round(float(row["median"]), 2)
                    })
                num_breakdown.append({
                    "feature": col,
                    "class_data": class_points
                })
            result["numeric_vs_class"] = num_breakdown

            # Ranked categorical features vs class
            cat_cols = [c for c in df.select_dtypes(include=["object", "category"]).columns if c != target_column]
            cat_breakdown = []
            for col in cat_cols[:2]:
                ctab = pd.crosstab(clean_df[col], clean_df[target_column], normalize="index") * 100
                items = []
                for cat_val in ctab.index[:6]:
                    entry = {"category": str(cat_val)}
                    for target_cls in ctab.columns:
                        entry[str(target_cls)] = round(float(ctab.loc[cat_val, target_cls]), 1)
                    items.append(entry)
                cat_breakdown.append({
                    "feature": col,
                    "categories": items,
                    "target_classes": [str(c) for c in ctab.columns]
                })
            result["categorical_vs_class"] = cat_breakdown

        else:
            # Regression: scatter plot sample (up to 120 points) for top correlated feature
            scatter_data = []
            if numeric_features:
                primary_feat = numeric_features[0]
                sample_sub = clean_df[[primary_feat, target_column]].dropna()
                if len(sample_sub) > 120:
                    sample_sub = sample_sub.sample(n=120, random_state=42)
                for _, r in sample_sub.iterrows():
                    scatter_data.append({
                        "x": round(float(r[primary_feat]), 2),
                        "y": round(float(r[target_column]), 2)
                    })
                result["scatter"] = {
                    "x_feature": primary_feat,
                    "y_feature": target_column,
                    "points": scatter_data
                }

        return result
