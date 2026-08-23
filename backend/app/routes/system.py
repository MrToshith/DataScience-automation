from fastapi import APIRouter
from ..services.llm import llm_service
from ..utils.helpers import sanitize_for_json

router = APIRouter(prefix="/api/system", tags=["System"])


@router.get("/status")
def get_system_status():
    ollama_info = llm_service.check_health()
    return sanitize_for_json({
        "status": "online",
        "llm": {
            "provider": "Ollama",
            "available": ollama_info["available"],
            "active_model": ollama_info["active_model"],
            "installed_models": ollama_info["models"]
        },
        "engine": "Scikit-learn + Pandas"
    })
