from dotenv import load_dotenv
from faster_whisper import WhisperModel
from src.utils.logger import get_logger
from src.utils.audio import extract_audio
from pathlib import Path
import wave
import numpy as np
import os
import tempfile

logger = get_logger(__name__)

load_dotenv()
MODEL_SIZE = os.getenv("MODEL_SIZE", "medium")
model = None

def speechModel():
    global model
    if model is None:
        model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
        logger.info("model is ready")
    return model

def loadWav(wavPath: Path):
    with wave.open(str(wavPath), "rb") as f:
        frames = f.readframes(f.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

def timeStamps(seconds: float) -> str:
    hour, rest = divmod(int(seconds), 3600)
    minute, sec = divmod(int(rest), 60)

    if hour:
        return f"{hour:02d}:{minute:02d}:{sec:02d}"
    return f"{minute:02d}:{sec:02d}"


def runWhisper(wavPath: Path, language: str | None):
    whisper = speechModel()

    segments, info = whisper.transcribe(
        loadWav(wavPath),
        language=language,
        vad_filter=True,
        beam_size=1
    )

    segmentList = [
        {
            "start": seg.start,
            "end": seg.end,
            "text": seg.text.strip()
        }
        for seg in segments
    ]

    return segmentList, info

def transcribe(filePath: str | Path, language: str | None = None) -> dict:
    filePath = Path(filePath)

    with tempfile.TemporaryDirectory() as tmp:
        wav_path = extract_audio(filePath, Path(tmp) / "audio.wav")

        try:
            segments, info = runWhisper(wav_path, language)
        except ValueError:
            if language is None:
                raise

            logger.warning(f"Unsupported language: {language}. Using auto detection.")
            segments, info = runWhisper(wav_path, None)

    text = " ".join(seg["text"] for seg in segments if seg["text"])

    if not text:
        logger.warning(f"No speech found in {filePath.name}")

    logger.info(f"Transcribed {filePath.name} ({info.language})")

    return {
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "text": text,
        "segments": segments,
    }



