
from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel, HttpUrl
from app.services.project_service import clone_git_repository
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

class GitImportRequest(BaseModel):
    repository_url: HttpUrl


@router.post("/import-git")
def import_git_repository(request: GitImportRequest):
    result = clone_git_repository(str(request.repository_url))

    return {
        "success": True,
        "message": "Git repository imported successfully.",
        "project": result,
    }
