
import re
import shutil
from pathlib import Path

from src.utils.constants import UPLOAD_DIR, SUPPORTED_EXTENSIONS
from src.utils.logger import get_logger

logger = get_logger(__name__)

SAFE_ID = re.compile(r"[A-Za-z0-9_-]+")


def _chunk_dir(file_id: str) -> Path:
    
    if not SAFE_ID.fullmatch(file_id):
        raise ValueError("bad file_id")
    return UPLOAD_DIR / file_id


def get_file_type(filename: str) -> str | None:
   
    ext = Path(filename).suffix.lower()
    for file_type, extensions in SUPPORTED_EXTENSIONS.items():
        if ext in extensions:
            return file_type
    return None


def save_chunk(file_id: str, index: int, data: bytes) -> Path:
    
    if index < 0:
        raise ValueError("index must be >= 0")
    folder = _chunk_dir(file_id)
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"{index:06d}.part"   
    path.write_bytes(data)
    return path


def merge_chunks(file_id: str, total: int, filename: str) -> Path:
   
    folder = _chunk_dir(file_id)
    parts = sorted(folder.glob("*.part"))
    if len(parts) != total:
        raise ValueError(f"expected {total} chunks, got {len(parts)}")

    safe_name = Path(filename).name      
    if not safe_name:
        raise ValueError("bad filename")
    out_path = folder / safe_name

    with open(out_path, "wb") as out_file:
        for part in parts:
            with open(part, "rb") as part_file:
                shutil.copyfileobj(part_file, out_file)

   
    for part in parts:
        part.unlink()

    logger.info(f"Merged {total} chunks into {out_path}")
    return out_path


def delete_upload(file_id: str) -> None:
    
    shutil.rmtree(_chunk_dir(file_id), ignore_errors=True)