
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.retrieval_service import (
    index_project,
    retrieve_code,
)

router = APIRouter()


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)


@router.post("/{project_id}/index")
def index_project_endpoint(project_id: str):
    result = index_project(project_id)

    return {
        "success": True,
        "message": "Project indexed successfully.",
        "index": result,
    }


@router.post("/{project_id}/search")
def search_project_endpoint(
    project_id: str,
    request: SearchRequest,
):
    result = retrieve_code(
        project_id=project_id,
        query=request.query,
        top_k=request.top_k,
    )

    return {
        "success": True,
        "message": "Semantic search completed.",
        "search": result,
    }
