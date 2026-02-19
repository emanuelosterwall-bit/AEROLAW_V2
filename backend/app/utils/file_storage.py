from pathlib import Path

from app.config import settings


def get_upload_path(filename: str) -> Path:
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir / filename


def file_exists(filename: str) -> bool:
    return get_upload_path(filename).exists()
