from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.assistant_service import ask_code_assistant

router = APIRouter()


class AssistantRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
    )


@router.post("/{project_id}/ask")
async def ask_assistant(
    project_id: str,
    request: AssistantRequest,
):

    result = await ask_code_assistant(
        project_id=project_id,
        question=request.question,
        top_k=request.top_k,
    )

    return {
        "success": True,
        "message": "AI response generated successfully.",
        "assistant": result,
    }