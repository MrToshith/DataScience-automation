import numpy as np
import pandas as pd
from pathlib import Path
from ..utils.helpers import SAMPLES_DIR

SAMPLE_DATASETS = [
    {
        "id": "sample_student_performance",
        "name": "Student Academic Performance",
        "filename": "student_academic_performance.csv",
        "description": "Predict student performance category (High, Medium, Low) based on GPA, attendance, study habits, and coding projects.",
        "problem_type": "classification",
        "target_column": "Academic_Performance",
        "num_rows": 1200,
        "num_cols": 8
    },
    {
        "id": "sample_customer_churn",
        "name": "Telecom Customer Churn",
        "filename": "customer_churn.csv",
        "description": "Predict whether a telecommunications subscriber will cancel their subscription (Yes/No).",
        "problem_type": "classification",
        "target_column": "Churn",
        "num_rows": 1500,
        "num_cols": 9
    },
    {
        "id": "sample_house_prices",
        "name": "Residential House Prices",
        "filename": "residential_house_prices.csv",
        "description": "Estimate residential property sale price based on square footage, overall quality, garage capacity, and build year.",
        "problem_type": "regression",
        "target_column": "SalePrice",
        "num_rows": 1000,
        "num_cols": 9
    },
    {
        "id": "sample_employee_attrition",
        "name": "Employee Attrition Risk",
        "filename": "employee_attrition.csv",
        "description": "Assess employee turnover risk (Voluntary Departure) using tenure, compensation, overtime status, and role satisfaction.",
        "problem_type": "classification",
        "target_column": "Attrition",
        "num_rows": 1100,
        "num_cols": 9
    },
    {
        "id": "sample_fraud_detection_leaky",
        "name": "Financial Fraud (With Suspicious Proxy Feature)",
        "filename": "fraud_detection_leaky.csv",
        "description": "Benchmark dataset with a subtle target proxy variable ('Account_Risk_Proxy_Code') designed to test agentic leakage detection and feature ablation.",
        "problem_type": "classification",
        "target_column": "Is_Fraudulent",
        "num_rows": 1400,
        "num_cols": 8
    }
]


def generate_sample_datasets():
    """Generates synthetic realistic datasets for instant testing without manual file search."""
    np.random.seed(42)

    # 1. Student Academic Performance
    n = 1200
    student_ids = [f"STU_{10000 + i}" for i in range(n)]
    cgpa = np.random.normal(3.1, 0.55, n).clip(1.5, 4.0).round(2)
    study_hours = np.random.normal(18, 6, n).clip(2, 45).round(1)
    attendance = np.random.normal(82, 10, n).clip(45, 100).round(1)
    projects = np.random.poisson(3.5, n).clip(0, 10)
    prog_skill = np.random.choice(["Beginner", "Intermediate", "Advanced"], size=n, p=[0.35, 0.45, 0.20])
    internships = np.random.choice([0, 1, 2], size=n, p=[0.6, 0.3, 0.1])
    extracurricular = np.random.choice(["None", "Sports", "Music", "Debate", "Robotics"], size=n)

    score = (
        cgpa * 28 +
        study_hours * 0.8 +
        attendance * 0.3 +
        projects * 4.5 +
        internships * 8.0 +
        np.where(prog_skill == "Advanced", 12, np.where(prog_skill == "Intermediate", 6, 0)) +
        np.random.normal(0, 7, n)
    )
    performance = pd.qcut(score, q=[0, 0.30, 0.70, 1.0], labels=["Low", "Medium", "High"])

    df_student = pd.DataFrame({
        "Student_ID": student_ids,
        "CGPA": cgpa,
        "Study_Hours_Per_Week": study_hours,
        "Attendance_Percentage": attendance,
        "Projects_Completed": projects,
        "Programming_Skill": prog_skill,
        "Internship_Experience": internships,
        "Extracurricular_Activity": extracurricular,
        "Academic_Performance": performance.astype(str)
    })
    for col in ["Study_Hours_Per_Week", "Attendance_Percentage", "Extracurricular_Activity"]:
        df_student.loc[df_student.sample(frac=0.015, random_state=42).index, col] = np.nan

    df_student.to_csv(SAMPLES_DIR / "sample_student_performance.csv", index=False)

    # 2. Customer Churn
    n = 1500
    cust_ids = [f"CUST-{20000 + i}" for i in range(n)]
    tenure = np.random.randint(1, 72, n)
    contract = np.random.choice(["Month-to-Month", "One Year", "Two Year"], size=n, p=[0.55, 0.25, 0.20])
    monthly_charges = np.random.normal(68, 28, n).clip(18.5, 120.0).round(2)
    total_charges = (tenure * monthly_charges + np.random.normal(0, 50, n)).clip(20).round(2)
    tech_support = np.random.choice(["Yes", "No", "No internet"], size=n, p=[0.35, 0.45, 0.20])
    internet_service = np.random.choice(["Fiber optic", "DSL", "No"], size=n, p=[0.45, 0.35, 0.20])
    payment_method = np.random.choice(["Electronic check", "Mailed check", "Bank transfer", "Credit card"], size=n)

    churn_prob = (
        0.35 +
        np.where(contract == "Month-to-Month", 0.30, -0.20) +
        (monthly_charges / 200.0) -
        (tenure / 140.0) +
        np.where(tech_support == "No", 0.15, -0.10) +
        np.random.normal(0, 0.1, n)
    ).clip(0.05, 0.95)
    churn = np.where(np.random.rand(n) < churn_prob, "Yes", "No")

    df_churn = pd.DataFrame({
        "CustomerID": cust_ids,
        "TenureMonths": tenure,
        "MonthlyCharges": monthly_charges,
        "TotalCharges": total_charges,
        "ContractType": contract,
        "TechSupport": tech_support,
        "InternetService": internet_service,
        "PaymentMethod": payment_method,
        "Churn": churn
    })
    df_churn.to_csv(SAMPLES_DIR / "sample_customer_churn.csv", index=False)

    # 3. House Prices (Regression)
    n = 1000
    overall_qual = np.random.choice(range(3, 11), size=n, p=[0.05, 0.10, 0.25, 0.30, 0.18, 0.08, 0.03, 0.01])
    gr_liv_area = np.random.normal(1600, 480, n).clip(600, 4200).round(0)
    total_bsmt = (gr_liv_area * 0.65 + np.random.normal(0, 180, n)).clip(0, 2500).round(0)
    garage_cars = np.random.choice([0, 1, 2, 3], size=n, p=[0.08, 0.30, 0.48, 0.14])
    year_built = np.random.randint(1950, 2024, n)
    neighborhood = np.random.choice(["NorthRidge", "CollegeCreek", "Downtown", "OldTown", "MeadowVillage", "Gilbert"], size=n)
    full_bath = np.random.choice([1, 2, 3], size=n, p=[0.35, 0.55, 0.10])
    lot_area = np.random.normal(9500, 3200, n).clip(2000, 30000).round(0)

    price = (
        45000 +
        overall_qual * 22000 +
        gr_liv_area * 78 +
        total_bsmt * 35 +
        garage_cars * 16000 +
        (year_built - 1950) * 850 +
        full_bath * 9000 +
        lot_area * 1.8 +
        np.random.normal(0, 18000, n)
    ).clip(60000).round(-2)

    df_house = pd.DataFrame({
        "OverallQuality": overall_qual,
        "GrLivArea": gr_liv_area,
        "TotalBsmtSF": total_bsmt,
        "GarageCars": garage_cars,
        "YearBuilt": year_built,
        "Neighborhood": neighborhood,
        "FullBath": full_bath,
        "LotArea": lot_area,
        "SalePrice": price
    })
    df_house.to_csv(SAMPLES_DIR / "sample_house_prices.csv", index=False)

    # 4. Employee Attrition
    n = 1100
    emp_ids = [f"EMP_{30000 + i}" for i in range(n)]
    age = np.random.randint(21, 60, n)
    monthly_income = (age * 160 + np.random.normal(2500, 1200, n)).clip(2200, 18000).round(0)
    total_working_years = (age - np.random.randint(18, 25, n)).clip(1, 40)
    years_at_company = (total_working_years * np.random.uniform(0.1, 0.8, n)).clip(0, 25).round(0)
    job_role = np.random.choice(["Software Engineer", "Sales Executive", "Research Scientist", "HR Specialist", "Product Manager"], size=n)
    overtime = np.random.choice(["Yes", "No"], size=n, p=[0.30, 0.70])
    job_satisfaction = np.random.choice([1, 2, 3, 4], size=n, p=[0.15, 0.25, 0.35, 0.25])
    work_life = np.random.choice([1, 2, 3, 4], size=n, p=[0.10, 0.30, 0.45, 0.15])

    attr_prob = (
        0.25 +
        np.where(overtime == "Yes", 0.28, -0.08) -
        (job_satisfaction * 0.08) -
        (work_life * 0.06) -
        (monthly_income / 35000) -
        (years_at_company / 60) +
        np.random.normal(0, 0.08, n)
    ).clip(0.04, 0.92)
    attrition = np.where(np.random.rand(n) < attr_prob, "Yes", "No")

    df_emp = pd.DataFrame({
        "EmployeeID": emp_ids,
        "Age": age,
        "MonthlyIncome": monthly_income,
        "TotalWorkingYears": total_working_years,
        "YearsAtCompany": years_at_company,
        "JobRole": job_role,
        "OverTime": overtime,
        "JobSatisfaction": job_satisfaction,
        "Attrition": attrition
    })
    df_emp.to_csv(SAMPLES_DIR / "sample_employee_attrition.csv", index=False)

    # 5. Financial Fraud (With intentionally leaky proxy feature)
    n = 1400
    tx_ids = [f"TX_{40000 + i}" for i in range(n)]
    amount = np.random.exponential(120, n).clip(5, 5000).round(2)
    cust_age = np.random.randint(18, 75, n)
    foreign = np.random.choice(["Domestic", "International"], size=n, p=[0.85, 0.15])
    device_trust = np.random.uniform(0, 100, n).round(1)
    failed_attempts = np.random.poisson(0.4, n).clip(0, 6)

    # Real latent fraud probability
    latent_fraud_p = (
        0.08 +
        (amount / 4000.0) +
        np.where(foreign == "International", 0.25, 0.0) -
        (device_trust / 250.0) +
        (failed_attempts * 0.12)
    ).clip(0.01, 0.95)
    is_fraud = np.where(np.random.rand(n) < latent_fraud_p, "Fraud", "Legitimate")

    # Synthetic target proxy feature that leaks the outcome with ~99% accuracy
    proxy_score = np.where(is_fraud == "Fraud", np.random.normal(92, 4, n), np.random.normal(15, 6, n)).clip(0, 100).round(1)

    df_fraud = pd.DataFrame({
        "Transaction_ID": tx_ids,
        "Transaction_Amount": amount,
        "Customer_Age": cust_age,
        "Transaction_Type": foreign,
        "Device_Trust_Score": device_trust,
        "Failed_PIN_Attempts": failed_attempts,
        "Account_Risk_Proxy_Code": proxy_score,  # Leaky proxy feature!
        "Is_Fraudulent": is_fraud
    })
    df_fraud.to_csv(SAMPLES_DIR / "sample_fraud_detection_leaky.csv", index=False)
