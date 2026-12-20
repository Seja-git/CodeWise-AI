
import json
from pathlib import Path
from datetime import datetime, timezone

from fastapi import HTTPException

from app.core.config import EXTRACTED_PATH
from app.services.project_service import get_project
from app.analyzer.file_scanner import discover_files
from app.analyzer.python_analyzer import analyze_python_file
from app.analyzer.metrics import calculate_project_metrics


def analyze_project(project_id: str) -> dict:
    """
    Analyze all supported source files in an uploaded project.
    """

    metadata = get_project(project_id)

    project_root = Path(metadata["extracted_path"]).resolve()

    # Ensure the analysis root belongs to CodeWise storage.
    storage_root = EXTRACTED_PATH.resolve()

    if not project_root.is_relative_to(storage_root):
        raise HTTPException(
            status_code=400,
            detail="Invalid project storage path."
        )

    if not project_root.exists():
        raise HTTPException(
            status_code=404,
            detail="Extracted project directory not found."
        )

    try:
        source_files = discover_files(str(project_root))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    file_results = [
        analyze_python_file(file_path, project_root)
        for file_path in source_files
    ]

    metrics = calculate_project_metrics(file_results)

    report = {
        "project_id": project_id,
        "project_name": metadata["original_filename"],
        "analysis_status": "completed",
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "supported_language": "Python",
        "metrics": metrics,
        "files": file_results,
    }

    report_path = project_root / "analysis.json"

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    return report


def get_analysis(project_id: str) -> dict:
    metadata = get_project(project_id)
    project_root = Path(metadata["extracted_path"]).resolve()

    if not project_root.is_relative_to(EXTRACTED_PATH.resolve()):
        raise HTTPException(
            status_code=400,
            detail="Invalid project storage path."
        )

    report_path = project_root / "analysis.json"

    if not report_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Analysis not found. Run project analysis first."
        )

    return json.loads(report_path.read_text(encoding="utf-8"))
