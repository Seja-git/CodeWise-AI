
from fastapi import APIRouter

from app.services.analysis_service import (
    analyze_project,
    get_analysis,
)

router = APIRouter()


@router.post("/{project_id}/run")
def run_analysis(project_id: str):
    report = analyze_project(project_id)

    return {
        "success": True,
        "message": "Project analysis completed successfully.",
        "analysis": report,
    }


@router.get("/{project_id}")
def retrieve_analysis(project_id: str):
    report = get_analysis(project_id)

    return {
        "success": True,
        "analysis": report,
    }
