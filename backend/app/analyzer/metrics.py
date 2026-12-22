
def calculate_project_metrics(file_results: list[dict]) -> dict:

    successful = [
        file for file in file_results
        if file.get("status") == "success"
    ]

    failed = [
        file for file in file_results
        if file.get("status") != "success"
    ]

    return {
        "total_files": len(file_results),
        "successfully_analyzed": len(successful),
        "failed_files": len(failed),

        "total_lines": sum(
            file.get("total_lines", 0)
            for file in successful
        ),

        "code_lines": sum(
            file.get("code_lines", 0)
            for file in successful
        ),

        "comment_lines": sum(
            file.get("comment_lines", 0)
            for file in successful
        ),

        "blank_lines": sum(
            file.get("blank_lines", 0)
            for file in successful
        ),

        "total_functions": sum(
            file.get("function_count", 0)
            for file in successful
        ),

        "total_classes": sum(
            file.get("class_count", 0)
            for file in successful
        ),

        "total_imports": sum(
            len(file.get("imports", []))
            for file in successful
        ),

        "estimated_complexity": sum(
            file.get("complexity", 0)
            for file in successful
        ),
    }
