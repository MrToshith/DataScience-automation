from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..schemas.models import PipelineRunRequest
from ..services.run_manager import RunManager
from ..utils.helpers import sanitize_for_json, RUNS_DIR, load_json

router = APIRouter(prefix="/api/runs", tags=["Runs Management"])


@router.post("")
def create_run(req: PipelineRunRequest):
    """Creates and starts an autonomous data science run."""
    try:
        result = RunManager.start_run(
            dataset_id=req.dataset_id,
            target_column=req.target_column,
            problem_type=req.problem_type,
            run_mode=req.run_mode or "fast",
            async_execution=False
        )
        return sanitize_for_json(result)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Run failed: {str(e)}")


@router.get("/{run_id}")
def get_run(run_id: str):
    """Returns persisted state and artifacts for a run."""
    run_data = RunManager.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    return sanitize_for_json(run_data)


@router.get("/{run_id}/events")
def get_run_events(run_id: str, since_index: int = Query(0, ge=0)):
    """Returns real-time chronological event log for a run with optional cursor."""
    events = RunManager.get_events(run_id, since_index=since_index)
    return sanitize_for_json({"run_id": run_id, "events": events, "count": len(events)})


@router.get("/{run_id}/activity")
def get_run_activity(run_id: str):
    """Returns complete normalized activity log for a run."""
    run_data = RunManager.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    events = run_data.get("activity") or run_data.get("agent_timeline") or []
    return sanitize_for_json({"run_id": run_id, "activity": events})


@router.get("/{run_id}/results")
def get_run_results(run_id: str):
    """Returns final stable result payload for a run."""
    run_data = RunManager.get_run(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    return sanitize_for_json(run_data)


@router.get("/latest/{dataset_id}")
def get_latest_dataset_run(dataset_id: str):
    """Returns the latest run associated with a dataset."""
    path = RUNS_DIR / f"latest_{dataset_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"No previous runs found for dataset '{dataset_id}'.")
    return sanitize_for_json(load_json(path))
