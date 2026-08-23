import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def run_all_tests():
    print("=== Testing Autonomous Data Science Platform (Dual-Mode Architecture) ===")

    # 1. Root & Health
    r = client.get("/")
    assert r.status_code == 200, f"Root endpoint failed: {r.text}"
    print("[PASS] 1. GET / -> 200 OK")

    # 2. System Status & Exact llama3.1:8b Readiness
    r = client.get("/api/system/status")
    assert r.status_code == 200
    sys_status = r.json()
    assert "llm" in sys_status
    assert "agentic_ready" in sys_status["llm"]
    print(f"[PASS] 2. GET /api/system/status -> Online: {sys_status['llm']['online']}, Agentic Ready: {sys_status['llm']['agentic_ready']}, Configured Model: {sys_status['llm']['configured_model']}")

    # 3. Samples List (5 Benchmark Datasets)
    r = client.get("/api/samples")
    assert r.status_code == 200
    samples = r.json()
    assert len(samples) >= 5
    leaky_sample = next((s for s in samples if s["id"] == "sample_fraud_detection_leaky"), None)
    assert leaky_sample is not None, "Leaky fraud demo dataset missing from samples."
    print(f"[PASS] 3. GET /api/samples -> {len(samples)} benchmark datasets available (including Leaky Proxy Demo)")

    # 4. Load Sample Dataset
    r = client.post("/api/samples/sample_student_performance/load")
    assert r.status_code == 200
    prof = r.json()
    assert prof["dataset_id"] == "sample_student_performance"
    assert prof["num_rows"] == 1200
    print(f"[PASS] 4. POST /api/samples/sample_student_performance/load -> Loaded {prof['num_rows']} rows, detected target: '{prof['detected_target']}'")

    # 5. Run Fast Automation Pipeline (Classification)
    r = client.post("/api/runs", json={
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
    assert run_clf["status"] == "COMPLETED"
    assert len(run_clf["pipeline_stages"]) == 9
    print(f"[PASS] 5. POST /api/runs (Fast Automation) -> Run ID: {run_id_clf}, Best Model: {best_clf['model_name']}, Macro F1: {best_clf['metrics']['macro_f1']}")

    # 6. Event Stream Cursoring
    r_events = client.get(f"/api/runs/{run_id_clf}/events?since_index=0")
    assert r_events.status_code == 200
    events_data = r_events.json()
    assert events_data["count"] >= 9
    print(f"[PASS] 6. GET /api/runs/{run_id_clf}/events -> Streamed {events_data['count']} chronological server events")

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

    # 8. Run Regression Pipeline (House Prices)
    r = client.post("/api/samples/sample_house_prices/load")
    assert r.status_code == 200

    r = client.post("/api/runs", json={
        "dataset_id": "sample_house_prices",
        "target_column": "SalePrice",
        "problem_type": "regression",
        "run_mode": "fast"
    })
    assert r.status_code == 200
    run_reg = r.json()
    run_id_reg = run_reg["run_id"]
    best_reg = run_reg["models"]["best_model"]
    print(f"[PASS] 8. POST /api/runs (Regression) -> Run ID: {run_id_reg}, Best Model: {best_reg['model_name']}, RMSE: {best_reg['metrics']['rmse']}, R2: {best_reg['metrics']['r2']}")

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
    assert pred_reg["confidence"] is None, "Regression predictions must not invent classification confidence."
    print(f"[PASS] 9. POST /api/predict (Regression) -> Predicted Sale Price: ${pred_reg['prediction_label']}, Factors: {len(pred_reg['top_factors'])}")

    # 10. Get Report & Markdown Export
    r = client.get(f"/api/report/{run_id_clf}")
    assert r.status_code == 200
    r_md = client.get(f"/api/report/{run_id_clf}/markdown")
    assert r_md.status_code == 200
    assert "# Autonomous Data Science Report" in r_md.text
    print(f"[PASS] 10. GET /api/report/{run_id_clf}/markdown -> Generated {len(r_md.text)} bytes of executive Markdown")

    # 11. Run on Leaky Proxy Dataset (Verify Leakage Flagging)
    r_leaky = client.post("/api/runs", json={
        "dataset_id": "sample_fraud_detection_leaky",
        "target_column": "Is_Fraudulent",
        "problem_type": "classification",
        "run_mode": "fast"
    })
    assert r_leaky.status_code == 200
    leaky_res = r_leaky.json()
    assert leaky_res["leakage"]["status"] in ["WARNING", "HIGH_RISK"]
    print(f"[PASS] 11. Leaky Dataset Audit -> Flagged: {leaky_res['leakage']['status']} ('{leaky_res['leakage']['headline']}')")

    # 12. Gating Test: Agentic mode requirement check
    if not sys_status["llm"]["agentic_ready"]:
        r_agentic = client.post("/api/runs", json={
            "dataset_id": "sample_student_performance",
            "run_mode": "agentic"
        })
        assert r_agentic.status_code == 400
        assert "requires the exact model" in r_agentic.json()["detail"]
        print(f"[PASS] 12. Exact Model Gating -> Correctly rejected when llama3.1:8b is not installed: '{r_agentic.json()['detail'][:60]}...'")

    print("\n[ALL TESTS PASSED SUCCESSFULLY!]")


if __name__ == "__main__":
    run_all_tests()
