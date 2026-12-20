
def calculate_project_metrics(file_results: list[dict]) -> dict:
    successful_files = [
        item for item in file_results
        if item["status"] == "success"
    ]

    failed_files = [
        item for item in file_results
        if item["status"] != "success"
    ]

    return {
        "total_files": len(file_results),
        "successfully_analyzed": len(successful_files),
        "failed_files": len(failed_files),

        "total_lines": sum(
            item.get("total_lines", 0)
            for item in successful_files
        ),

        "code_lines": sum(
            item.get("code_lines", 0)
            for item in successful_files
        ),

        "comment_lines": sum(
            item.get("comment_lines", 0)
            for item in successful_files
        ),

        "blank_lines": sum(
            item.get("blank_lines", 0)
            for item in successful_files
        ),

        "total_functions": sum(
            item.get("function_count", 0)
            for item in successful_files
        ),

        "total_classes": sum(
            item.get("class_count", 0)
            for item in successful_files
        ),

        "total_imports": sum(
            len(item.get("imports", []))
            for item in successful_files
        ),

        "estimated_complexity": sum(
            item.get("complexity", 0)
            for item in successful_files
        ),
    }
