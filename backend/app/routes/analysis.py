from fastapi import APIRouter, HTTPException
from ..schemas.models import PipelineRunRequest
from ..services.orchestrator import PipelineOrchestrator
from ..utils.helpers import sanitize_for_json, RUNS_DIR, load_json

router = APIRouter(prefix="/api/pipeline", tags=["Pipeline Execution"])


@router.post("/run")
def run_autonomous_pipeline(req: PipelineRunRequest):
    try:
        result = PipelineOrchestrator.run_pipeline(
            dataset_id=req.dataset_id,
            target_column=req.target_column,
            problem_type=req.problem_type,
            run_mode=req.run_mode or "fast"
        )
        return sanitize_for_json(result)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Autonomous pipeline encountered an error: {str(e)}")


@router.get("/{run_id}")
def get_pipeline_run(run_id: str):
    run_data = PipelineOrchestrator.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    return sanitize_for_json(run_data)


@router.get("/latest/{dataset_id}")
def get_latest_dataset_run(dataset_id: str):
    path = RUNS_DIR / f"latest_{dataset_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"No previous runs found for dataset '{dataset_id}'.")
    return sanitize_for_json(load_json(path))
