
from fastapi import APIRouter
from datetime import datetime, timezone

router = APIRouter()


@router.get("/health")
def health_check():
    """
    Check whether the CodeWise backend is running.
    """
    return {
        "status": "success",
        "application": "CodeWise",
        "message": "Backend is running successfully!",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
