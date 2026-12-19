
from fastapi import FastAPI

from app.core.config import settings
from app.api.health import router as health_router
from app.api.projects import router as projects_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered software intelligence platform "
        "for automated code analysis and semantic retrieval."
    ),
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
