
import json
import uuid
import zipfile
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone

from fastapi import HTTPException, UploadFile

from app.core.config import (
    UPLOAD_PATH,
    EXTRACTED_PATH,
    settings,
)

MAX_UPLOAD_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
MAX_EXTRACTED_FILES = settings.MAX_EXTRACTED_FILES
MAX_UNCOMPRESSED_BYTES = 200 * 1024 * 1024


def get_project_metadata_path(project_id: str) -> Path:
    return EXTRACTED_PATH / project_id / "project.json"


async def upload_project(file: UploadFile) -> dict:
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Only ZIP files are supported."
        )

    project_id = str(uuid.uuid4())
    zip_path = UPLOAD_PATH / f"{project_id}.zip"
    project_folder = EXTRACTED_PATH / project_id

    total_size = 0

    try:
        # Save upload while enforcing the compressed upload limit.
        with zip_path.open("wb") as destination:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="ZIP file exceeds the upload size limit."
                    )

                destination.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded ZIP file is empty."
            )

        if not zipfile.is_zipfile(zip_path):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is not a valid ZIP archive."
            )

        project_folder.mkdir(parents=True, exist_ok=False)

        with zipfile.ZipFile(zip_path, "r") as archive:
            members = archive.infolist()

            if len(members) > MAX_EXTRACTED_FILES:
                raise HTTPException(
                    status_code=413,
                    detail="ZIP contains too many files."
                )

            total_uncompressed = sum(
                member.file_size for member in members
            )

            if total_uncompressed > MAX_UNCOMPRESSED_BYTES:
                raise HTTPException(
                    status_code=413,
                    detail="Extracted project is too large."
                )

            for member in members:
                # Reject symbolic links.
                unix_mode = member.external_attr >> 16
                if (unix_mode & 0o170000) == 0o120000:
                    raise HTTPException(
                        status_code=400,
                        detail="ZIP contains an unsupported symbolic link."
                    )

                # Reject absolute paths and traversal paths.
                member_path = PurePosixPath(member.filename)

                if (
                    member_path.is_absolute()
                    or ".." in member_path.parts
                    or "\\" in member.filename
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="ZIP contains an unsafe file path."
                    )

                target = (project_folder / Path(*member_path.parts)).resolve()

                if not target.is_relative_to(project_folder.resolve()):
                    raise HTTPException(
                        status_code=400,
                        detail="ZIP contains an unsafe file path."
                    )

            # Extract only after every archive member passes validation.
            for member in members:
                archive.extract(member, project_folder)

        metadata = {
            "project_id": project_id,
            "original_filename": Path(file.filename).name,
            "status": "uploaded",
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
            "file_count": sum(
                1 for p in project_folder.rglob("*") if p.is_file()
            ),
            "extracted_path": str(project_folder),
            "zip_size_bytes": total_size,
        }

        metadata_path = get_project_metadata_path(project_id)
        metadata_path.write_text(
            json.dumps(metadata, indent=4),
            encoding="utf-8"
        )

        return metadata

    except Exception:
        # Do not leave incomplete uploads or extraction folders behind.
        if zip_path.exists():
            zip_path.unlink()

        if project_folder.exists():
            import shutil
            shutil.rmtree(project_folder, ignore_errors=True)

        raise

    finally:
        await file.close()


def get_project(project_id: str) -> dict:
    metadata_path = get_project_metadata_path(project_id)

    if not metadata_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return json.loads(metadata_path.read_text(encoding="utf-8"))
