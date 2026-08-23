from fastapi import APIRouter, HTTPException, Response
from ..services.orchestrator import PipelineOrchestrator
from ..utils.helpers import sanitize_for_json

router = APIRouter(prefix="/api/report", tags=["Report"])


@router.get("/{run_id}")
def get_report(run_id: str):
    run_data = PipelineOrchestrator.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    
    report = run_data.get("report")
    if not report:
        raise HTTPException(status_code=404, detail="Report has not been generated for this run.")
    return sanitize_for_json(report)


@router.get("/{run_id}/markdown")
def download_report_markdown(run_id: str):
    run_data = PipelineOrchestrator.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")

    report = run_data.get("report", {})
    dataset = report.get("dataset_overview", {})
    best_model = report.get("best_model", {})
    quality = report.get("data_quality_and_cleaning", {})
    validation = report.get("validation_and_sanity", {})

    md_lines = [
        f"# {report.get('title', 'Autonomous Data Science Report')}",
        f"*Generated autonomously on: {report.get('generated_at', 'N/A')}*\n",
        "## 1. Executive Summary",
        f"{report.get('executive_summary', 'N/A')}\n",
        "## 2. Dataset Overview",
        f"- **Filename**: {dataset.get('filename')}",
        f"- **Dimensions**: {dataset.get('num_rows'):,} rows × {dataset.get('num_cols')} columns",
        f"- **Missing Data**: {dataset.get('missing_cells_pct')}% of total cells",
        f"- **Duplicate Rows**: {dataset.get('duplicate_rows')}",
        f"- **Target Column**: `{dataset.get('detected_target')}` ({dataset.get('problem_type')})\n",
        "## 3. Data Cleaning & Transformations",
    ]

    for act in quality.get("actions_taken", []):
        md_lines.append(f"- {act}")

    md_lines.append("\n## 4. Key Exploratory Findings")
    for finding in report.get("eda_findings", []):
        md_lines.append(f"- {finding}")

    md_lines.append("\n## 5. Model Selection & Performance")
    md_lines.append(f"- **Champion Algorithm**: **{best_model.get('model_name')}**")
    for metric_name, val in best_model.get("metrics", {}).items():
        md_lines.append(f"  - **{metric_name.replace('_', ' ').title()}**: `{val}`")

    md_lines.append("\n## 6. Top Predictive Drivers")
    for idx, feat in enumerate(report.get("explainability", {}).get("top_features", []), 1):
        md_lines.append(f"{idx}. **{feat.get('feature')}**: {feat.get('importance')}% relative importance")

    md_lines.append("\n## 7. Data Leakage & Sanity Audit")
    md_lines.append(f"- **Status**: `{validation.get('status')}` (Risk Level: {validation.get('risk_level')})")
    md_lines.append(f"- **Assessment**: {validation.get('reason')}\n")

    md_lines.append("## 8. Strategic Recommendations")
    md_lines.append(f"{report.get('strategic_recommendations', 'N/A')}\n")

    content = "\n".join(md_lines)
    return Response(
        content=content,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename=report_{run_id}.md"}
    )
