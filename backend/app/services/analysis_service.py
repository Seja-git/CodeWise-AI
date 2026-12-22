import json
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

from fastapi import HTTPException

from app.core.config import EXTRACTED_PATH
from app.services.project_service import get_project
from app.analyzer.file_scanner import discover_files
from app.analyzer.metrics import calculate_project_metrics
from app.analyzer.multi_language_analyzer import analyze_source_file


def analyze_project(project_id: str) -> dict:
    """
    Analyze all supported programming languages in a project.
    """

    metadata = get_project(project_id)

    project_root = Path(
        metadata["extracted_path"]
    ).resolve()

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
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    file_results = []

    for file_path in source_files:
        result = analyze_source_file(
            file_path,
            project_root
        )
        file_results.append(result)

    metrics = calculate_project_metrics(file_results)

    # Language-wise statistics
    language_summary = {}

    for result in file_results:

        language = result.get(
            "language",
            "unknown"
        )

        if language not in language_summary:
            language_summary[language] = {
                "total_files": 0,
                "successful_files": 0,
                "failed_files": 0,
                "total_functions": 0,
                "total_classes": 0,
            }

        language_summary[language]["total_files"] += 1

        if result.get("status") == "success":
            language_summary[language]["successful_files"] += 1

        else:
            language_summary[language]["failed_files"] += 1

        language_summary[language]["total_functions"] += (
            result.get("function_count", 0)
        )

        language_summary[language]["total_classes"] += (
            result.get("class_count", 0)
        )

    report = {
        "project_id": project_id,
        "project_name": metadata["original_filename"],
        "analysis_status": "completed",
        "analyzed_at": datetime.now(timezone.utc).isoformat(),

        "supported_languages": list(
            language_summary.keys()
        ),

        "language_summary": language_summary,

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

    project_root = Path(
        metadata["extracted_path"]
    ).resolve()

    if not project_root.is_relative_to(
        EXTRACTED_PATH.resolve()
    ):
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

    return json.loads(
        report_path.read_text(encoding="utf-8")
    )
