

from pathlib import Path

from app.analyzer.file_scanner import (
    discover_files,
    detect_language,
)

CHUNK_SIZE = 80
CHUNK_OVERLAP = 15


def chunk_source_file(
    file_path: Path,
    project_root: Path
) -> list[dict]:

    source = file_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    lines = source.splitlines()

    if not lines:
        return []

    relative_path = file_path.relative_to(
        project_root
    ).as_posix()

    language = detect_language(file_path)

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(lines):

        end = min(
            start + CHUNK_SIZE,
            len(lines)
        )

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

    files = discover_files(str(project_root))

    for file_path in files:
        try:
            all_chunks.extend(
                chunk_source_file(
                    file_path,
                    project_root
                )
            )
        except (OSError, UnicodeError):
            continue

    return all_chunks
