# Autonomous Data Science Platform

> **Simple backend architecture + strong data science logic + polished frontend.**

An autonomous, agentic AI platform that takes any tabular CSV dataset and automatically performs the entire data science lifecycle: profiling, target detection, hygiene sanitization, exploratory data analysis (EDA), justified feature engineering, leakage audits, candidate model benchmarking, explainability, strategic report generation, and interactive real-time predictions.

---

## 1. System Architecture

```text
User / Browser
      ↓
React + Vite Frontend (Tailwind CSS + Recharts)
      ↓ (REST API)
FastAPI Backend
      ↓
Lightweight AI Agents (Analyst, Cleaning, EDA, Feature, Model, Leakage, Report)
      ↓
Deterministic Engine (Pandas + Scikit-learn + NumPy + Joblib)
      ↓ (Optional reasoning & synthesis)
Ollama (Local LLM e.g. llama3.1:8b) / Deterministic Fallback Engine
      ↓
Persisted Model Pipelines & Run Artifacts
```

### Agent Roles

1. **Dataset Analyst Agent**: Inspects column types, uniqueness, and heuristics to automatically identify target candidate and determine problem type (`classification` vs `regression`).
2. **Data Cleaning Agent**: Detects identifier columns, constant features, duplicates, and missing values; formulates transparent imputation and encoding plans.
3. **EDA Agent**: Computes target class distributions, continuous histograms, Pearson correlation matrices, collinearity pairs, and feature-vs-target stratifications.
4. **Feature Engineering Agent**: Inspects skewness, date/time components, rare categories (<2%), and collinearity (>0.98); applies justified mathematical transformations fitted strictly on training data.
5. **Model Selection Agent**: Trains baseline and candidate algorithms (Logistic Regression, Decision Trees, Random Forests, Gradient Boosting / Ridge Regression), ranks models, and selects the champion based on Macro F1 or RMSE.
6. **Leakage & Sanity Check Agent**: Rigorously audits train/test isolation, checks for perfect score anomalies (1.0), verifies dominant single-feature weights, and flags risk ratings.
7. **Report Agent**: Synthesizes pipeline results into a structured executive report with actionable business recommendations.

---

## 2. Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- (Optional) [Ollama](https://ollama.com/) running locally with `llama3.1:8b` (The platform automatically uses built-in deterministic reasoning if Ollama is offline).

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API docs will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open your browser at [http://localhost:5173](http://localhost:5173).

---

## 3. Key Pages & Features

- **Upload & 1-Click Samples**: Upload your own CSV or test instantly with pre-configured datasets (Student Academic Performance, Telecom Customer Churn, House Prices, Employee Attrition).
- **Dashboard**: High-level overview displaying dataset metrics, pipeline verification status (10/10 verified stages), champion model showcase, and baseline improvement (+pp).
- **Dataset & Hygiene**: Interactive column schema table, missing values audit, and changelog of actions taken.
- **Exploratory Data Analysis (EDA)**: Interactive Recharts visualizations including Target Distribution, Correlation Heatmap Matrix, Feature Distributions, and Feature vs Target relationships.
- **Model Leaderboard**: Complete benchmark comparison table (Accuracy, Macro F1, Precision, Recall, ROC-AUC / RMSE, MAE, R²), Feature Importance chart, Confusion Matrix, and Data Leakage checklist.
- **Executive Report**: Structured, formal report with Executive Summary, Dataset Overview, EDA Insights, Model Deep Dive, and Strategic Recommendations. Supports 1-click Markdown (.md) download and printing.
- **Live Prediction & Attribution**: Dynamic input form bounded by dataset distributions for real-time inference with model confidence and factor attribution ("Why?").

---

## 4. Testing

Run the automated backend test suite:

```bash
cd backend
python test_api_endpoints.py
```
