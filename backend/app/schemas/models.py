from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class ColumnSchema(BaseModel):
    name: str
    dtype: str
    inferred_type: str  # numeric, categorical, datetime, boolean, id
    missing_count: int
    missing_pct: float
    unique_count: int
    unique_ratio: float
    is_constant: bool
    is_id_candidate: bool
    sample_values: List[Any]
    stats: Optional[Dict[str, Any]] = None


class DatasetProfileSchema(BaseModel):
    dataset_id: str
    filename: str
    num_rows: int
    num_cols: int
    total_missing_cells: int
    missing_cells_pct: float
    duplicate_rows_count: int
    duplicate_rows_pct: float
    columns: List[ColumnSchema]
    sample_data: List[Dict[str, Any]]
    detected_target: Optional[str] = None
    detected_problem_type: Optional[str] = None
    target_candidates: List[Dict[str, Any]] = []


class AnalysisRunRequest(BaseModel):
    dataset_id: str
    target_column: Optional[str] = None
    problem_type: Optional[str] = None  # 'classification' or 'regression'


# Alias for backward compatibility if needed
PipelineRunRequest = AnalysisRunRequest


class PredictRequest(BaseModel):
    features: Dict[str, Any]


class PredictResponse(BaseModel):
    prediction: Any
    prediction_label: Optional[str] = None
    confidence: Optional[float] = None
    probabilities: Optional[Dict[str, float]] = None
    top_factors: List[Dict[str, Any]] = []
    explanation: Optional[str] = None


class SampleDatasetInfo(BaseModel):
    id: str
    name: str
    filename: str
    description: str
    problem_type: str
    target_column: str
    num_rows: int
    num_cols: int
