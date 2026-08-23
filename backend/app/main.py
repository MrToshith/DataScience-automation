from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .routes import upload, samples, analysis, runs, prediction, report, system
from .services.sample_datasets import generate_sample_datasets


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize sample datasets in background
    generate_sample_datasets()
    yield


app = FastAPI(
    title="Autonomous Data Science Platform API",
    description="Agentic Data Science Platform orchestrating deterministic ML pipelines with AI reasoning.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(upload.router)
app.include_router(samples.router)
app.include_router(analysis.router)
app.include_router(runs.router)
app.include_router(prediction.router)
app.include_router(report.router)
app.include_router(system.router)


@app.get("/")
def root():
    return {
        "name": "Autonomous Data Science Platform API",
        "status": "running",
        "docs": "/docs"
    }
