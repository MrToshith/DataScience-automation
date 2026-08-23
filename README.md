# Autonomous Data Science Platform

> **Simple backend architecture + strong data science logic + polished frontend.**

An automated data science application that takes any tabular CSV dataset and performs an end-to-end data science analysis: data profiling, cleaning, exploratory data analysis, feature transformations, model benchmarking, validation audit, executive report generation, and interactive inference.

---

## 1. System Architecture

```text
User / Browser
      ↓
React + Vite Frontend (Tailwind CSS + Recharts + Lucide Icons)
      ↓ (REST API)
FastAPI Backend (`backend/app/main.py`)
      ↓
Pipeline Orchestrator (`backend/app/services/orchestrator.py`)
      ↓
Deterministic Core Data Science Engine (`backend/app/services/`)
  ├─ Profiling (ProfilerService)
  ├─ Cleaning & Sanitization (CleanerService)
  ├─ Exploratory Analysis (EDAService)
  ├─ Feature Engineering (FeatureEngineeringService)
  ├─ Model Benchmarking (ModelingService)
  ├─ Leakage & Sanity Audit (LeakageCheckerService)
  ├─ Model Explainability (ExplainabilityService)
  └─ Executive Report (ReportService)
      ↓
JSON Run Artifacts (`storage/runs/`) + Fitted Pipeline (`storage/models/`)
```

---

## 2. Analysis Workflow Stages

| Stage | Title | Description |
| :--- | :--- | :--- |
| **Understand** | Understanding the data | Inspects rows, columns, missing values, and inferred data types. |
| **Frame** | Defining the goal | Identifies target variable and frames classification vs regression. |
| **Prepare** | Preparing the dataset | Prunes IDs/constants, handles missing data, and establishes 80/20 holdout splits. |
| **Explore** | Exploring patterns | Generates target distributions, feature relationships, and correlation matrices. |
| **Engineer** | Improving features | Applies log transforms, rare category encoding, and standard scaling on training split. |
| **Train** | Comparing models | Benchmarks candidate algorithms and dummy baseline on holdout test set. |
| **Validate** | Checking reliability | Audits holdout split integrity, target proxies, and flags near-perfect scores. |
| **Explain** | Explaining the result | Computes global feature weights and input schema for inference. |
| **Report** | Preparing your report | Synthesizes an executive summary and strategic deployment recommendations. |

---

## 3. How to Run

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
*Swagger documentation available at [http://localhost:8000/docs](http://localhost:8000/docs).*

### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```
*Open your browser at [http://localhost:5173](http://localhost:5173).*

---

## 4. Automated Testing

Run the deterministic test suite:

```bash
cd backend
python test_api_endpoints.py
```
