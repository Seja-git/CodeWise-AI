
from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".py",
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
}


def discover_files(project_path: str) -> list[Path]:
    """
    Discover supported source files recursively.
    """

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
