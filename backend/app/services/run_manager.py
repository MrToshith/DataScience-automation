import uuid
import threading
import pandas as pd
from typing import Dict, Any, Optional, List
from pathlib import Path

from .fast_orchestrator import FastAutomationOrchestrator
from .agentic_orchestrator import AgenticOrchestrator
from ..utils.helpers import DATASETS_DIR, SAMPLES_DIR, RUNS_DIR, load_json, save_json, sanitize_for_json


class RunManager:
    _active_runs: Dict[str, Dict[str, Any]] = {}
    _lock = threading.Lock()

    @classmethod
    def start_run(
        cls,
        dataset_id: str,
        target_column: Optional[str] = None,
        problem_type: Optional[str] = None,
        run_mode: str = "fast",
        async_execution: bool = False
    ) -> Dict[str, Any]:
        """Initiates a new autonomous run."""
        run_id = f"run_{uuid.uuid4().hex[:10]}"

        # Locate dataset
        csv_path = DATASETS_DIR / f"{dataset_id}.csv"
        if not csv_path.exists():
            csv_path = SAMPLES_DIR / f"{dataset_id}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"Dataset '{dataset_id}' not found in storage.")

        filename = csv_path.name
        try:
            df_raw = pd.read_csv(csv_path)
        except UnicodeDecodeError:
            df_raw = pd.read_csv(csv_path, encoding="latin1")

        if df_raw.empty:
            raise ValueError("Uploaded dataset is completely empty.")
        if df_raw.shape[0] < 10:
            raise ValueError(f"Dataset has only {df_raw.shape[0]} rows. Supervised ML requires at least 10 rows.")

        def _execute():
            try:
                if run_mode == "agentic":
                    res = AgenticOrchestrator.run(
                        run_id=run_id,
                        dataset_id=dataset_id,
                        filename=filename,
                        df_raw=df_raw,
                        user_target=target_column,
                        user_problem_type=problem_type
                    )
                else:
                    res = FastAutomationOrchestrator.run(
                        run_id=run_id,
                        dataset_id=dataset_id,
                        filename=filename,
                        df_raw=df_raw,
                        user_target=target_column,
                        user_problem_type=problem_type
                    )
                with cls._lock:
                    cls._active_runs[run_id] = res
            except Exception as e:
                with cls._lock:
                    cls._active_runs[run_id] = {
                        "run_id": run_id,
                        "status": "FAILED",
                        "error": str(e)
                    }

        if async_execution:
            thread = threading.Thread(target=_execute, daemon=True)
            thread.start()
            return {
                "run_id": run_id,
                "dataset_id": dataset_id,
                "run_mode": run_mode,
                "status": "RUNNING"
            }
        else:
            _execute()
            run_data = cls.get_run(run_id)
            if run_data.get("status") == "FAILED":
                raise RuntimeError(run_data.get("error", "Run execution failed."))
            return run_data

    @classmethod
    def get_run(cls, run_id: str) -> Optional[Dict[str, Any]]:
        with cls._lock:
            if run_id in cls._active_runs:
                return cls._active_runs[run_id]

        run_file = RUNS_DIR / f"{run_id}.json"
        if run_file.exists():
            return load_json(run_file)
        return None

    @classmethod
    def get_events(cls, run_id: str, since_index: int = 0) -> List[Dict[str, Any]]:
        run_data = cls.get_run(run_id)
        if not run_data:
            return []
        events = run_data.get("activity") or run_data.get("agent_timeline") or []
        if since_index < len(events):
            return events[since_index:]
        return []
