import uuid
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException
from ..services.profiler import ProfilerService
from ..utils.helpers import DATASETS_DIR, sanitize_for_json

router = APIRouter(prefix="/api/upload", tags=["Upload"])


@router.post("")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename.endswith((".csv", ".CSV", ".txt")):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload a valid CSV file.")

    dataset_id = f"ds_{uuid.uuid4().hex[:10]}"
    file_path = DATASETS_DIR / f"{dataset_id}.csv"

    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        # Parse with Pandas
        try:
            df = pd.read_csv(file_path)
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding="latin1")

        if df.empty:
            raise HTTPException(status_code=400, detail="The uploaded CSV file contains no data.")

        if df.shape[0] < 5:
            raise HTTPException(status_code=400, detail=f"The uploaded CSV has only {df.shape[0]} rows. At least 5 rows are required.")

        profile = ProfilerService.profile_dataframe(df, dataset_id=dataset_id, filename=file.filename)
        return sanitize_for_json(profile)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process CSV: {str(e)}")
