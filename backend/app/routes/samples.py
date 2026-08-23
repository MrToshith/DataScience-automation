import shutil
import pandas as pd
from fastapi import APIRouter, HTTPException
from ..services.sample_datasets import SAMPLE_DATASETS, generate_sample_datasets
from ..services.profiler import ProfilerService
from ..utils.helpers import SAMPLES_DIR, DATASETS_DIR, sanitize_for_json

router = APIRouter(prefix="/api/samples", tags=["Sample Datasets"])


@router.get("")
def list_sample_datasets():
    # Ensure sample CSVs exist on disk
    generate_sample_datasets()
    return sanitize_for_json(SAMPLE_DATASETS)


@router.post("/{sample_id}/load")
def load_sample_dataset(sample_id: str):
    generate_sample_datasets()
    sample_meta = next((s for s in SAMPLE_DATASETS if s["id"] == sample_id), None)
    if not sample_meta:
        raise HTTPException(status_code=404, detail=f"Sample dataset '{sample_id}' not found.")

    src_file = SAMPLES_DIR / f"{sample_id}.csv"
    if not src_file.exists():
        generate_sample_datasets()

    dst_file = DATASETS_DIR / f"{sample_id}.csv"
    shutil.copyfile(src_file, dst_file)

    df = pd.read_csv(dst_file)
    profile = ProfilerService.profile_dataframe(df, dataset_id=sample_id, filename=sample_meta["filename"])
    
    # Pre-populate detected targets matching the sample
    profile["detected_target"] = sample_meta["target_column"]
    profile["detected_problem_type"] = sample_meta["problem_type"]
    return sanitize_for_json(profile)
