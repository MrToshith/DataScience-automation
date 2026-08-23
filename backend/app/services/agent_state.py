import time
import datetime
from typing import Dict, Any, List, Optional
from ..utils.helpers import save_json, load_json, sanitize_for_json, RUNS_DIR


class AgentState:
    def __init__(self, run_id: str, dataset_id: str, filename: str, mode: str = "agentic", agent_model: str = "llama3.1:8b"):
        self.run_id = run_id
        self.dataset_id = dataset_id
        self.filename = filename
        self.mode = mode
        self.agent_model = agent_model
        self.status = "RUNNING"  # "RUNNING", "COMPLETED", "FAILED"
        self.created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.start_time = time.time()
        self.total_duration_seconds = 0.0

        # Stages & Activities
        self.activity_events: List[Dict[str, Any]] = []
        self.pipeline_stages: List[Dict[str, Any]] = []
        self.completed_actions: List[str] = []
        self.decision_history: List[Dict[str, Any]] = []
        self.warnings: List[str] = []
        self.observations: List[str] = []

        # Data Science Artifacts
        self.profile: Dict[str, Any] = {}
        self.task: Dict[str, Any] = {}
        self.cleaning: Dict[str, Any] = {}
        self.eda: Dict[str, Any] = {}
        self.feature_engineering: Dict[str, Any] = {}
        self.models: Dict[str, Any] = {}
        self.leakage: Dict[str, Any] = {}
        self.explainability: Dict[str, Any] = {}
        self.report: Dict[str, Any] = {}
        self.ablation_history: Optional[Dict[str, Any]] = None

    def log_event(
        self,
        event_type: str,
        stage: str,
        action: Optional[str] = None,
        decision_summary: Optional[str] = None,
        tool_finding: Optional[str] = None,
        duration: float = 0.0,
        objective: Optional[str] = None
    ) -> Dict[str, Any]:
        """Appends a new chronological event and updates state."""
        event_idx = len(self.activity_events)
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        evt = {
            "id": event_idx,
            "timestamp": ts,
            "type": event_type,  # "DECISION", "TOOL_EXECUTION", "WARNING", "STAGE_COMPLETE"
            "stage": stage,
            "action": action,
            "decision_summary": decision_summary or "",
            "tool_finding": tool_finding or "",
            "objective": objective or "",
            "duration_seconds": round(duration, 3)
        }
        self.activity_events.append(evt)
        self.persist()
        return evt

    def update_stage(self, stage_id: str, name: str, title: str, summary: str, duration: float, status: str = "completed"):
        # Update or append
        existing = next((s for s in self.pipeline_stages if s["id"] == stage_id), None)
        if existing:
            existing["status"] = status
            existing["duration_seconds"] = round(duration, 3)
            existing["summary"] = summary
        else:
            self.pipeline_stages.append({
                "id": stage_id,
                "name": name,
                "title": title,
                "status": status,
                "duration_seconds": round(duration, 3),
                "summary": summary
            })
        self.persist()

    def add_warning(self, msg: str):
        if msg not in self.warnings:
            self.warnings.append(msg)
            self.log_event("WARNING", "Validation", tool_finding=msg)

    def add_observation(self, obs: str):
        if obs not in self.observations:
            self.observations.append(obs)

    def finish(self, status: str = "COMPLETED"):
        self.status = status
        self.total_duration_seconds = round(time.time() - self.start_time, 3)
        self.persist()

    def to_dict(self) -> Dict[str, Any]:
        """Builds complete JSON-serializable representation."""
        p_type = self.task.get("problem_type", "classification")
        target_col = self.task.get("target_column", "Target")

        return sanitize_for_json({
            "run_id": self.run_id,
            "dataset_id": self.dataset_id,
            "run_mode": self.mode,
            "agent_model": self.agent_model,
            "status": self.status,
            "created_at": self.created_at,
            "total_duration_seconds": round(time.time() - self.start_time, 3) if self.status == "RUNNING" else self.total_duration_seconds,
            "pipeline_stages": self.pipeline_stages,
            "activity": self.activity_events,
            "agent_timeline": self.activity_events,  # Backward compatibility
            "warnings": self.warnings,
            "observations": self.observations,
            "completed_actions": self.completed_actions,
            "decision_history": self.decision_history,
            "dataset": {
                "dataset_id": self.dataset_id,
                "filename": self.filename,
                "num_rows": self.profile.get("num_rows", 0),
                "num_cols": self.profile.get("num_cols", 0),
                "missing_cells_pct": self.profile.get("missing_cells_pct", 0),
                "total_missing_cells": self.profile.get("total_missing_cells", 0),
                "duplicate_rows_count": self.profile.get("duplicate_rows_count", 0),
                "duplicate_rows_pct": self.profile.get("duplicate_rows_pct", 0),
                "columns": self.profile.get("columns", []),
                "sample_data": self.profile.get("sample_data", [])
            },
            "analysis": {
                "target_column": target_col,
                "problem_type": p_type,
                "explanation": f"Framed as {p_type} task targeting '{target_col}'."
            },
            "cleaning": self.cleaning,
            "eda": self.eda,
            "feature_engineering": self.feature_engineering,
            "models": self.models,
            "leakage": self.leakage,
            "explainability": self.explainability,
            "report": self.report,
            "ablation_history": self.ablation_history
        })

    def persist(self):
        """Saves active state to disk."""
        data = self.to_dict()
        run_file = RUNS_DIR / f"{self.run_id}.json"
        save_json(run_file, data)
        latest_file = RUNS_DIR / f"latest_{self.dataset_id}.json"
        save_json(latest_file, data)
