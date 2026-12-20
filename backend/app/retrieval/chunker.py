
import ast
from pathlib import Path


SUPPORTED_EXTENSIONS = {".py"}

CHUNK_SIZE = 80
CHUNK_OVERLAP = 15


def chunk_python_file(file_path: Path, project_root: Path) -> list[dict]:
    """
    Split a Python file into overlapping source-code chunks.
    Preserve source line numbers for retrieval.
    """

    source = file_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    lines = source.splitlines()
    if not lines:
        return []

    relative_path = file_path.relative_to(project_root).as_posix()

    # Parse to confirm whether this is valid Python.
    try:
        ast.parse(source)
        language = "python"
    except SyntaxError:
        language = "python"

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(lines):
        end = min(start + CHUNK_SIZE, len(lines))
        content = "\n".join(lines[start:end])

        if content.strip():
            chunks.append({
                "id": f"{relative_path}:{chunk_index}",
                "content": content,
                "file_path": relative_path,
                "start_line": start + 1,
                "end_line": end,
                "language": language,
                "chunk_index": chunk_index,
            })

            chunk_index += 1

        if end == len(lines):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def chunk_project(project_root: Path) -> list[dict]:
    all_chunks = []

    for file_path in sorted(project_root.rglob("*.py")):
        if any(
            part in {
                ".git", ".venv", "venv",
                "__pycache__", "node_modules"
            }
            for part in file_path.relative_to(project_root).parts
        ):
            continue

        all_chunks.extend(
            chunk_python_file(file_path, project_root)
        )

    return all_chunks
