# app/utils.py

import os
import pathlib
import uuid
import hashlib
import logging

logger = logging.getLogger(__name__)


ALLOWED_EXTS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 5


def safe_filename(original: str) -> str:
    ext = pathlib.Path(original).suffix.lower()
    if ext not in ALLOWED_EXTS:
        raise ValueError("Unsupported file type")
    return f"{uuid.uuid4().hex}{ext}"


def validate_file_size(file):
    file.file.seek(0, os.SEEK_END)
    size_mb = file.file.tell() / (1024 * 1024)
    file.file.seek(0)
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError("File too large")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()