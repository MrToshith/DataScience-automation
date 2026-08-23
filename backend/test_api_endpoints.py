import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def run_all_tests():
    print("=== Testing Automated Data Science Platform (Deterministic ML Pipeline) ===")

    # 1. Root & Health
    r = client.get("/")
    assert r.status_code == 200, f"Root endpoint failed: {r.text}"
    print("[PASS] 1. GET / -> 200 OK")

    # 2. System Status
    r = client.get("/api/system/status")
    assert r.status_code == 200
    sys_status = r.json()
    assert sys_status["status"] == "online"
    assert "Scikit-learn" in sys_status["engine"]
    print(f"[PASS] 2. GET /api/system/status -> {sys_status['engine']} ({sys_status['mode']})")

    # 3. Samples List (4 Benchmark Datasets)
    r = client.get("/api/samples")
    assert r.status_code == 200
    samples = r.json()
    assert len(samples) >= 4
    print(f"[PASS] 3. GET /api/samples -> {len(samples)} benchmark datasets available")

    # 4. Load Sample Dataset
    r = client.post("/api/samples/sample_student_performance/load")
    assert r.status_code == 200
    prof = r.json()
    assert prof["dataset_id"] == "sample_student_performance"
    assert prof["num_rows"] == 1200
    print(f"[PASS] 4. POST /api/samples/sample_student_performance/load -> Loaded {prof['num_rows']} rows, detected target: '{prof['detected_target']}'")

    # 5. Run Automated Analysis (Classification)
    r = client.post("/api/runs", json={
        "dataset_id": "sample_student_performance",
        "target_column": "Academic_Performance",
        "problem_type": "classification"
    })
    assert r.status_code == 200, f"Analysis run failed: {r.text}"
    run_clf = r.json()
    run_id_clf = run_clf["run_id"]
    best_clf = run_clf["models"]["best_model"]
    assert run_clf["status"] == "COMPLETED"
    assert len(run_clf["pipeline_stages"]) == 9
    print(f"[PASS] 5. POST /api/runs (Classification) -> Run ID: {run_id_clf}, Best Model: {best_clf['model_name']}, Macro F1: {best_clf['metrics']['macro_f1']}")

    # 6. Retrieve Run State
    r_run = client.get(f"/api/runs/{run_id_clf}")
    assert r_run.status_code == 200
    assert r_run.json()["run_id"] == run_id_clf
    print(f"[PASS] 6. GET /api/runs/{run_id_clf} -> Retrieved completed analysis with 9 stages in {run_clf['total_duration_seconds']}s")

    # 7. Predict on Classification Model (Strict Probability Confidence)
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
    assert pred_clf["prediction_label"] is not None
    assert pred_clf["confidence"] is not None
    print(f"[PASS] 7. POST /api/predict (Classification) -> Predicted: '{pred_clf['prediction_label']}', Real Confidence: {pred_clf['confidence']}%, Top Factors: {len(pred_clf['top_factors'])}")

    # 8. Load & Run Regression Pipeline (House Prices)
    r = client.post("/api/samples/sample_house_prices/load")
    assert r.status_code == 200

    r = client.post("/api/runs", json={
        "dataset_id": "sample_house_prices",
        "target_column": "SalePrice",
        "problem_type": "regression"
    })
    assert r.status_code == 200
    run_reg = r.json()
    run_id_reg = run_reg["run_id"]
    best_reg = run_reg["models"]["best_model"]
    print(f"[PASS] 8. POST /api/runs (Regression) -> Run ID: {run_id_reg}, Best Model: {best_reg['model_name']}, RMSE: {best_reg['metrics']['rmse']}, R2: {best_reg['metrics']['r2']}")

    # 9. Predict on Regression Model (No invented classification confidence)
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
    assert pred_reg["confidence"] is None, "Regression predictions must not invent classification confidence."
    print(f"[PASS] 9. POST /api/predict (Regression) -> Predicted Sale Price: ${pred_reg['prediction_label']}, Factors: {len(pred_reg['top_factors'])}")

    # 10. Get Report & Markdown Export
    r = client.get(f"/api/report/{run_id_clf}")
    assert r.status_code == 200
    r_md = client.get(f"/api/report/{run_id_clf}/markdown")
    assert r_md.status_code == 200
    assert "# Autonomous Data Science Report" in r_md.text or "# Automated Data Science Report" in r_md.text
    print(f"[PASS] 10. GET /api/report/{run_id_clf}/markdown -> Generated {len(r_md.text)} bytes of executive Markdown")

    print("\n[ALL 10 DETERMINISTIC ENDPOINT TESTS PASSED FLAWLESSLY!]")


if __name__ == "__main__":
    run_all_tests()
