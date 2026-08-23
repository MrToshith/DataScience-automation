from typing import Dict, Any, Optional
from .run_manager import RunManager
from ..utils.helpers import sanitize_for_json


class PipelineOrchestrator:
    @staticmethod
    def run_pipeline(
        dataset_id: str,
        target_column: Optional[str] = None,
        problem_type: Optional[str] = None,
        run_mode: Optional[str] = "fast"
    ) -> Dict[str, Any]:
        """Backward-compatible entry point delegating to RunManager."""
        res = RunManager.start_run(
            dataset_id=dataset_id,
            target_column=target_column,
            problem_type=problem_type,
            run_mode=run_mode or "fast",
            async_execution=False
        )
        return sanitize_for_json(res)

    @staticmethod
    def get_run(run_id: str) -> Optional[Dict[str, Any]]:
        return RunManager.get_run(run_id)
