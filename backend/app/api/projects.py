
from fastapi import APIRouter, UploadFile, File

from app.services.project_service import (
    upload_project,
    get_project,
)

router = APIRouter()


@router.post("/upload")
async def upload_project_endpoint(file: UploadFile = File(...)):
    result = await upload_project(file)

    return {
        "success": True,
        "message": "Project uploaded and extracted successfully.",
        "project": result,
    }


@router.get("/{project_id}")
def get_project_endpoint(project_id: str):
    project = get_project(project_id)

    return {
        "success": True,
        "project": project,
    }
