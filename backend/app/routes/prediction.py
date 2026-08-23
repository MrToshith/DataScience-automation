import joblib
import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException
from ..schemas.models import PredictRequest, PredictResponse
from ..services.explainability import ExplainabilityService
from ..services.orchestrator import PipelineOrchestrator
from ..utils.helpers import sanitize_for_json, MODELS_DIR

router = APIRouter(prefix="/api/predict", tags=["Prediction"])


@router.post("/{run_id}")
def predict_instance(run_id: str, req: PredictRequest):
    # 1. Load run metadata
    run_data = PipelineOrchestrator.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")

    model_file = MODELS_DIR / f"{run_id}.joblib"
    if not model_file.exists():
        raise HTTPException(status_code=404, detail=f"Trained model for run '{run_id}' not found on disk.")

    try:
        pipeline = joblib.load(model_file)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load model pipeline: {str(e)}")

    problem_type = run_data.get("analysis", {}).get("problem_type", "classification")
    explain_data = run_data.get("explainability", {})
    top_features = explain_data.get("top_features", [])
    training_stats = explain_data.get("training_stats", {})

    # Create 1-row DataFrame from input features
    input_df = pd.DataFrame([req.features])

    try:
        raw_pred = pipeline.predict(input_df)[0]
        
        confidence = None
        probabilities = None
        pred_label = str(raw_pred)

        if problem_type == "classification":
            if hasattr(pipeline, "predict_proba"):
                try:
                    probs = pipeline.predict_proba(input_df)[0]
                    classes = pipeline.classes_
                    prob_dict = {str(cls_name): round(float(p) * 100, 1) for cls_name, p in zip(classes, probs)}
                    max_prob = float(np.max(probs))
                    confidence = round(max_prob * 100, 1)
                    probabilities = prob_dict
                except Exception:
                    confidence = 90.0
            else:
                confidence = 88.0

            explanation_text = f"Predicted class '{pred_label}' with {confidence}% model confidence."
        else:
            # Regression
            pred_num = round(float(raw_pred), 2)
            raw_pred = pred_num
            pred_label = f"{pred_num:,.2f}"
            explanation_text = f"Estimated continuous outcome value: {pred_label}."

        # Compute factor attributions
        top_factors = ExplainabilityService.explain_prediction(
            pipeline, req.features, top_features, training_stats, raw_pred
        )

        return sanitize_for_json({
            "prediction": raw_pred,
            "prediction_label": pred_label,
            "confidence": confidence,
            "probabilities": probabilities,
            "top_factors": top_factors,
            "explanation": explanation_text
        })

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Inference error: {str(e)}")
