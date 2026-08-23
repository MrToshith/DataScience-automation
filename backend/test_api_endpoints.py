import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_all_tests():
    print("=== Testing FastAPI Integration Endpoints ===")
    
    # 1. Root & Health
    r = client.get("/")
    assert r.status_code == 200, f"Root endpoint failed: {r.text}"
    print("[PASS] GET / -> 200 OK")

    # 2. System Status
    r = client.get("/api/system/status")
    assert r.status_code == 200
    print("[PASS] GET /api/system/status -> 200 OK:", r.json())

    # 3. Samples List
    r = client.get("/api/samples")
    assert r.status_code == 200
    samples = r.json()
    assert len(samples) >= 4
    print(f"[PASS] GET /api/samples -> {len(samples)} sample datasets available")

    # 4. Load Sample Dataset
    r = client.post("/api/samples/sample_student_performance/load")
    assert r.status_code == 200
    prof = r.json()
    assert prof["dataset_id"] == "sample_student_performance"
    assert prof["num_rows"] == 1200
    print(f"[PASS] POST /api/samples/sample_student_performance/load -> Loaded {prof['num_rows']} rows, detected target: '{prof['detected_target']}'")

    # 5. Run Fast Automation Pipeline
    r = client.post("/api/pipeline/run", json={
        "dataset_id": "sample_student_performance",
        "target_column": "Academic_Performance",
        "problem_type": "classification",
        "run_mode": "fast"
    })
    assert r.status_code == 200, f"Fast pipeline run failed: {r.text}"
    run_clf = r.json()
    run_id_clf = run_clf["run_id"]
    best_clf = run_clf["models"]["best_model"]
    assert run_clf["run_mode"] == "fast"
    assert len(run_clf["pipeline_stages"]) >= 8
    print(f"[PASS] POST /api/pipeline/run (Fast Automation) -> Run ID: {run_id_clf}, Best Model: {best_clf['model_name']}, Macro F1: {best_clf['metrics']['macro_f1']}")

    # 5b. Run Agentic Reasoning Pipeline
    r_agent = client.post("/api/pipeline/run", json={
        "dataset_id": "sample_student_performance",
        "target_column": "Academic_Performance",
        "problem_type": "classification",
        "run_mode": "agentic"
    })
    assert r_agent.status_code == 200, f"Agentic pipeline run failed: {r_agent.text}"
    run_agentic = r_agent.json()
    assert run_agentic["run_mode"] == "agentic"
    assert len(run_agentic["agent_timeline"]) >= 5
    print(f"[PASS] POST /api/pipeline/run (Agentic Reasoning) -> Run ID: {run_agentic['run_id']}, Agent Decisions: {len(run_agentic['agent_timeline'])}, Model: {run_agentic['agent_model']}")

    # 6. Predict on Classification Model
    pred_req = {
        "features": {
            "CGPA": 3.85,
            "Study_Hours_Per_Week": 28.0,
            "Attendance_Percentage": 92.0,
            "Projects_Completed": 5,
            "Programming_Skill": "Advanced",
            "Internship_Experience": 1,
            "Extracurricular_Activity": "Robotics"
        }
    }
    r = client.post(f"/api/predict/{run_id_clf}", json=pred_req)
    assert r.status_code == 200
    pred_clf = r.json()
    print(f"[PASS] POST /api/predict (Classification) -> Predicted: '{pred_clf['prediction_label']}', Confidence: {pred_clf['confidence']}%, Top Factors: {len(pred_clf['top_factors'])}")

    # 7. Get Report & Markdown Export
    r = client.get(f"/api/report/{run_id_clf}")
    assert r.status_code == 200
    print(f"[PASS] GET /api/report/{run_id_clf} -> Report Title: '{r.json()['title']}'")

    r = client.get(f"/api/report/{run_id_clf}/markdown")
    assert r.status_code == 200
    assert "# Autonomous Data Science Report" in r.text
    print(f"[PASS] GET /api/report/{run_id_clf}/markdown -> Downloaded {len(r.text)} bytes of Markdown")

    # 8. Load & Run Regression Pipeline (House Prices)
    r = client.post("/api/samples/sample_house_prices/load")
    assert r.status_code == 200
    
    r = client.post("/api/pipeline/run", json={
        "dataset_id": "sample_house_prices",
        "target_column": "SalePrice",
        "problem_type": "regression"
    })
    assert r.status_code == 200
    run_reg = r.json()
    run_id_reg = run_reg["run_id"]
    best_reg = run_reg["models"]["best_model"]
    print(f"[PASS] POST /api/pipeline/run (Regression) -> Run ID: {run_id_reg}, Best Model: {best_reg['model_name']}, RMSE: {best_reg['metrics']['rmse']}, R2: {best_reg['metrics']['r2']}")

    # 9. Predict on Regression Model
    pred_req_reg = {
        "features": {
            "OverallQuality": 8,
            "GrLivArea": 2400.0,
            "TotalBsmtSF": 1400.0,
            "GarageCars": 2,
            "YearBuilt": 2012,
            "Neighborhood": "NorthRidge",
            "FullBath": 2,
            "LotArea": 11000.0
        }
    }
    r = client.post(f"/api/predict/{run_id_reg}", json=pred_req_reg)
    assert r.status_code == 200
    pred_reg = r.json()
    print(f"[PASS] POST /api/predict (Regression) -> Predicted Sale Price: ${pred_reg['prediction_label']}, Factors: {len(pred_reg['top_factors'])}")

    print("\n[SUCCESS] ALL FASTAPI INTEGRATION & PREDICTION ENDPOINTS PASSED FLAWLESSLY!")

if __name__ == "__main__":
    run_all_tests()
