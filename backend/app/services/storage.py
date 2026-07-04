from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings


class StorageService:
    async def save(self, file: UploadFile) -> tuple[str, int]:
        settings = get_settings()
        suffix = Path(file.filename or "resume").suffix.lower()
        safe_name = f"{uuid4()}{suffix}"
        path = settings.upload_dir / safe_name
        size = 0
        with path.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                out.write(chunk)
        return str(path), size
