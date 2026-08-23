# Autonomous Data Science Platform (Dual-Mode)

> **Simple backend architecture + strong data science logic + polished frontend.**

An autonomous, agentic AI platform that takes any tabular CSV dataset and automatically performs the entire data science lifecycle in two distinct execution modes:

1. **⚡ Fast Automation (Recommended)**: Reliable, ultra-fast deterministic data science pipeline with Scikit-learn + Pandas and lightweight AI explanations.
2. **✦ Agentic Reasoning (llama3.1:8b)**: Genuine AI agent loop where the local LLM dynamically inspects structured facts, selects actions from a constrained toolset, observes results, and steers the data science workflow.

---

## 1. System Architecture

```text
User / Browser
      ↓
React 19 + Vite Frontend (Tailwind CSS + Recharts + Lucide Icons)
      ↓ (REST API)
FastAPI Backend (`backend/app/main.py`)
      ↓
Pipeline Orchestrator (`backend/app/services/orchestrator.py`)
      ├─ Mode 1: Fast Automation (Deterministic fast path)
      └─ Mode 2: Agentic Reasoning (Iterative decision loop with llama3.1:8b)
      ↓
Shared Core Data Science Engine (`backend/app/services/`)
  ├─ Profiling (ProfilerService)
  ├─ Cleaning & Sanitization (CleanerService)
  ├─ Exploratory Analysis (EDAService)
  ├─ Feature Engineering (FeatureEngineeringService)
  ├─ Model Benchmarking (ModelingService)
  ├─ Leakage & Sanity Audit (LeakageCheckerService)
  ├─ Model Explainability (ExplainabilityService)
  └─ Executive Report (ReportService)
      ↓
Ollama (Local LLM `llama3.1:8b`) with Deterministic Fallback Engine
```

---

## 2. Human-Friendly Stage Names

| Short Label | Stage Title | Description |
| :--- | :--- | :--- |
| **Understand** | Understanding the Dataset | Inspects rows, columns, nulls, and column types. |
| **Frame** | Understanding the Prediction Task | Identifies target variable and frames classification vs regression. |
| **Prepare** | Preparing the Data & Cleaning | Prunes non-predictive IDs, handles duplicates, and establishes holdout test splits. |
| **Explore** | Exploring Patterns & Correlations | Generates target distributions and Pearson correlation matrices. |
| **Engineer** | Improving the Features | Evaluates skewness log transforms, rare category grouping, and collinearity. |
| **Train** | Training Candidate Models | Benchmarks candidate algorithms and dummy baselines on holdout splits. |
| **Validate** | Checking for Leakage & Sanity | Audits holdout splits, proxy variables, and flags near-perfect score anomalies. |
| **Explain** | Understanding the Winner | Computes global feature weights and local prediction factor attributions. |
| **Report** | Building the Final Report | Synthesizes an executive summary and strategic deployment recommendations. |

---

## 3. How to Run

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
*Swagger docs available at [http://localhost:8000/docs](http://localhost:8000/docs).*

### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```
*Open your browser at [http://localhost:5173](http://localhost:5173).*

### 3. (Optional) Run Ollama Locally

```bash
ollama run llama3.1:8b
```
*(If Ollama is offline, the platform automatically uses its built-in deterministic reasoning engine with zero latency).*

---

## 4. Testing

Run the automated test suite covering both Fast Automation and Agentic Reasoning:

```bash
cd backend
python test_api_endpoints.py
```
