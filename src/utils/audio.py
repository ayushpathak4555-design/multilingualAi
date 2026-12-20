
import shutil
import subprocess
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)


def check_ffmpeg() -> bool:
    
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
    


def extract_audio(
    input_path: str | Path,
    output_path: str | Path | None = None
) -> Path:
    

    input_path = Path(input_path)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    
    if output_path is None:
        output_path = input_path.with_name(
            f"{input_path.stem}_16k.wav"
        )
    else:
        output_path = Path(output_path)

    
    cmd = [
        "ffmpeg",
        "-y",
        "-i", str(input_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        str(output_path)
    ]

   
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

   
    if result.returncode != 0:
        logger.error(result.stderr[-500:])
        raise RuntimeError("ffmpeg failed")

   
    return output_path

def get_duration(path: str | Path) -> float:
    
    path = Path(path)

    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        logger.error(result.stderr[-500:])
        raise RuntimeError("ffprobe failed")

    return float(result.stdout.strip())