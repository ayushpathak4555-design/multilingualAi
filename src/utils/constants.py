
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma_db"
TTS_DIR = DATA_DIR / "tts_output"

DAILY_QUESTION_LIMIT = 5
UPLOAD_CHUNK_SIZE = 5 * 1024 * 1024

SUPPORTED_EXTENSIONS = {
    "video": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "audio": {".mp3", ".wav", ".m4a", ".ogg", ".flac"},
    "pdf": {".pdf"},
    "image": {".png", ".jpg", ".jpeg", ".webp", ".bmp"},
}

def ensure_dirs() -> None:
    """Create the data folders if they don't exist."""
    for d in (UPLOAD_DIR, CHROMA_DIR, TTS_DIR):
        d.mkdir(parents=True, exist_ok=True)
