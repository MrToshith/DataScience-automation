import joblib
import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException
from ..schemas.models import PredictRequest, PredictResponse
from ..utils.helpers import MODELS_DIR, RUNS_DIR, load_json, sanitize_for_json

router = APIRouter(prefix="/api/predict", tags=["Real-time Prediction"])


@router.post("/{run_id}", response_model=PredictResponse)
def execute_prediction(run_id: str, req: PredictRequest):
    """Executes real-time inference using the fitted scikit-learn model pipeline."""
    # 1. Load fitted model
    model_path = MODELS_DIR / f"{run_id}.joblib"
    if not model_path.exists():
        # Fallback to base run if ablation was performed
        base_id = run_id.replace("_ablation", "")
        model_path = MODELS_DIR / f"{base_id}.joblib"
        if not model_path.exists():
            raise HTTPException(status_code=404, detail=f"Fitted model artifact for run '{run_id}' not found.")

    try:
        pipeline = joblib.load(model_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load model pipeline: {str(e)}")

    # 2. Load run metadata
    run_file = RUNS_DIR / f"{run_id}.json"
    if not run_file.exists():
        base_id = run_id.replace("_ablation", "")
        run_file = RUNS_DIR / f"{base_id}.json"
        if not run_file.exists():
            raise HTTPException(status_code=404, detail=f"Run metadata for '{run_id}' not found.")

    run_data = load_json(run_file)
    p_type = run_data.get("analysis", {}).get("problem_type", "classification")
    explainability = run_data.get("explainability", {})
    top_features = explainability.get("top_features", [])
    training_stats = explainability.get("training_stats", {})

    # 3. Create DataFrame for inference
    input_df = pd.DataFrame([req.features])

    try:
        raw_pred = pipeline.predict(input_df)[0]
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Model inference failed on input features: {str(e)}")

    prediction_label = str(raw_pred)
    confidence = None
    probabilities = None

    # Calculate probabilities if supported
    if p_type == "classification":
        if hasattr(pipeline, "predict_proba"):
            try:
                probs = pipeline.predict_proba(input_df)[0]
                classes = pipeline.classes_
                prob_dict = {str(c): round(float(p) * 100, 1) for c, p in zip(classes, probs)}
                probabilities = prob_dict
                max_prob = float(np.max(probs))
                confidence = round(max_prob * 100, 1)
            except Exception:
                pass
    else:
        # Regression: format as numeric output
        try:
            num_val = float(raw_pred)
            prediction_label = f"{num_val:,.2f}"
        except Exception:
            prediction_label = str(raw_pred)

    # 4. Global Feature Importance + Typicality Attribution Factors
    top_factors = []
    for f_info in top_features[:5]:
        f_name = f_info.get("feature")
        if f_name in req.features:
            user_val = req.features[f_name]
            stats = training_stats.get(f_name, {})
            direction = "neutral"
            desc = ""

            if "mean" in stats and isinstance(user_val, (int, float)):
                mean_v = stats["mean"]
                std_v = max(stats.get("std", 1.0), 1e-4)
                z_score = (user_val - mean_v) / std_v

                if z_score > 0.6:
                    direction = "positive"
                    desc = f"Higher than dataset average ({user_val} vs avg {mean_v:.1f})."
                elif z_score < -0.6:
                    direction = "negative"
                    desc = f"Lower than dataset average ({user_val} vs avg {mean_v:.1f})."
                else:
                    direction = "neutral"
                    desc = f"Near typical population average ({user_val} vs avg {mean_v:.1f})."
            else:
                desc = f"Selected category '{user_val}'."

            top_factors.append({
                "feature": f_name,
                "importance_pct": f_info.get("importance", 0),
                "direction": direction,
                "user_value": user_val,
                "description": desc
            })

    return sanitize_for_json({
        "prediction": raw_pred,
        "prediction_label": prediction_label,
        "confidence": confidence,
        "probabilities": probabilities,
        "top_factors": top_factors,
        "explanation": f"Model prediction based on top predictive factors ({', '.join([f['feature'] for f in top_factors[:3]])})."
    })
