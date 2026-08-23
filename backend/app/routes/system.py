from fastapi import APIRouter

router = APIRouter(prefix="/api/system", tags=["System Status"])


@router.get("/status")
def get_system_status():
    """Returns local automated ML engine status."""
    return {
        "status": "online",
        "engine": "Scikit-learn + Pandas (Python 3.13)",
        "mode": "Automated Analysis"
    }
