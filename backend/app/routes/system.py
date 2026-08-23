from fastapi import APIRouter
from ..services.llm import llm_service

router = APIRouter(prefix="/api/system", tags=["System Status"])


@router.get("/status")
def get_system_status():
    """Returns local engine and exact Ollama llama3.1:8b readiness."""
    health = llm_service.check_health()
    return {
        "status": "online",
        "engine": "Scikit-learn + Pandas (Python 3.13)",
        "llm": {
            "provider": "Ollama",
            "online": health["ollama_online"],
            "agentic_ready": health["agentic_ready"],
            "configured_model": health["configured_model"],
            "installed_models": health["installed_models"],
            "active_model": health["active_model"]
        }
    }
