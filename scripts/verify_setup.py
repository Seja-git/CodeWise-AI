import sys
from pathlib import Path
import importlib.util


PROJECT_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DIRECTORIES = [
    "backend/app",
    "backend/app/core",
    "backend/app/analyzer",
    "backend/app/retrieval",
    "frontend",
    "sample_projects/demo_project",
    "storage/uploads",
    "storage/extracted",
    "storage/vector_db",
    "storage/reports",
    "docs"
]

REQUIRED_PACKAGES = [
    "fastapi",
    "uvicorn",
    "pydantic_settings",
    "dotenv"
]


def verify_python():

    print("\n--- Python Verification ---")

    print("Python version:", sys.version)

    if sys.version_info[:2] != (3, 12):
        print("WARNING: Project requires Python 3.12.")
    else:
        print("Python version verified.")


def verify_directories():

    print("\n--- Directory Verification ---")

    for directory in REQUIRED_DIRECTORIES:

        path = PROJECT_ROOT / directory

        if path.exists():
            print("[OK]", directory)
        else:
            print("[MISSING]", directory)


def verify_packages():

    print("\n--- Package Verification ---")

    for package in REQUIRED_PACKAGES:

        if importlib.util.find_spec(package):
            print("[OK]", package)
        else:
            print("[MISSING]", package)


def main():

    print("=" * 45)
    print("CODEWISE ENVIRONMENT VERIFICATION")
    print("=" * 45)

    verify_python()
    verify_directories()
    verify_packages()

    print("\nVerification completed.")


if __name__ == "__main__":
    main()