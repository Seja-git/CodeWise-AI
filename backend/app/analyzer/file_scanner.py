
from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cc": "cpp",
    ".hh": "cpp",
}

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".idea",
    ".pytest_cache",
    "target",
    "bin",
    "obj",
}


def discover_files(project_path: str) -> list[Path]:
    root = Path(project_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Project directory does not exist.")

    discovered = []

    for file_path in root.rglob("*"):
        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(root)

        if any(
            part in IGNORED_DIRECTORIES
            for part in relative_path.parts
        ):
            continue

        if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            discovered.append(file_path)

    return sorted(discovered)


def detect_language(file_path: Path) -> str:
    return SUPPORTED_EXTENSIONS.get(
        file_path.suffix.lower(),
        "unknown"
    )
