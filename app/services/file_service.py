from pathlib import Path
import uuid
from fastapi import UploadFile
from app.config import settings

def save_upload(file: UploadFile, user_id: str) -> str:
    """
    Save an uploaded file under uploads/<user_id>/<uuid>.<ext>
    Returns the absolute path on disk.
    """
    suffix = Path(file.filename).suffix
    fname = f"{uuid.uuid4()}{suffix}"
    user_dir = Path(settings.UPLOAD_DIR) / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    dest = user_dir / fname
    with dest.open("wb") as f:
        f.write(file.file.read())
    return str(dest)
