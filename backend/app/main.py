
from fastapi import FastAPI

from app.core.config import settings
from app.api.health import router as health_router
from app.api.projects import router as projects_router
from app.api.analysis import router as analysis_router
from app.api.retrieval import router as retrieval_router
from fastapi.middleware.cors import CORSMiddleware
from app.api import assistant

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered software intelligence platform "
        "for automated code analysis and semantic retrieval."
    ),
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to CodeWise API",
    }


app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["System"],
)

app.include_router(
    projects_router,
    prefix="/api/v1/projects",
    tags=["Project Ingestion"],
)

app.include_router(
    analysis_router,
    prefix="/api/v1/analysis",
    tags=["Static Code Analysis"],
)


app.include_router(
    retrieval_router,
    prefix="/api/v1/retrieval",
    tags=["Semantic Code Retrieval"],
)

app.include_router(
    assistant.router,
    prefix="/api/v1/assistant",
    tags=["AI Assistant"],
)