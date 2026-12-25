
import io
import re
from functools import lru_cache
from threading import Lock

import numpy as np
import soundfile as sf
import torch
from num2words import num2words
from transformers import VitsModel, VitsTokenizer

from src.utils.language import detect_language, to_mms_code
from src.utils.logger import get_logger

logger = get_logger(__name__)

MAX_CHUNK_CHARS = 200

model_lock = Lock() 

@lru_cache(maxsize=3)  
def load_model(mms_code):
    name = f"facebook/mms-tts-{mms_code}"
    logger.info(f"Loading {name}")
    tokenizer = VitsTokenizer.from_pretrained(name)
    model = VitsModel.from_pretrained(name).eval()
    return tokenizer, model


def clean_text(text):
    
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"^\s*(?:[-*+•]|\d+\.)\s+", "", text, flags=re.M)
    text = re.sub(r"[*_`#>|~]", " ", text)
    return re.sub(r"[^\S\n]+", " ", text).strip()


def split_into_chunks(text):
   
    chunks = []
    for sentence in re.split(r"(?<=[.!?।۔؟])\s+|\n+", text):
        current = ""
        for word in sentence.split():
            if current and len(current) + len(word) >= MAX_CHUNK_CHARS:
                chunks.append(current)
                current = word
            else:
                current = f"{current} {word}".strip()
        if any(char.isalnum() for char in current):
            chunks.append(current)
    return chunks


def spell_numbers(text, language):
    
    def to_words(match):
        try:
            return num2words(int(match.group()), lang=language)
        except (NotImplementedError, OverflowError):
            return match.group()

    text = re.sub(r"(?<=\d),(?=\d{3})", "", text) if language == "en" else text
    return re.sub(r"\d+", to_words, text)


def generate_audio(chunk, tokenizer, model):
    if tokenizer.is_uroman:  
        import uroman
        chunk = uroman.Uroman().romanize_string(chunk)

    inputs = tokenizer(chunk, return_tensors="pt")
    if inputs["input_ids"].shape[1] < 2:  
        return None

    with torch.inference_mode():
        return model(**inputs).waveform[0].numpy()


def text_to_speech(text, language=None):
    
    text = clean_text(text)
    if not split_into_chunks(text):
        raise ValueError("There is nothing to read")

    language = (language or detect_language(text)).lower().split("-")[0]
    mms_code = to_mms_code(language)
   

    with model_lock:
        try:
            tokenizer, model = load_model(mms_code)
        except OSError as error:
            raise ValueError(f"Could not load the voice for {language}") from error

        chunks = split_into_chunks(spell_numbers(text, language))
        rate = model.config.sampling_rate
        pause = np.zeros(rate // 4, dtype=np.float32)
        pieces = []
        for chunk in chunks:
            audio = generate_audio(chunk, tokenizer, model)
            if audio is not None:
                pieces += [audio, pause]

    if not pieces:
        raise ValueError("This voice can't read that text")

    buffer = io.BytesIO()
    sf.write(buffer, np.concatenate(pieces), rate, format="WAV")
    return buffer.getvalue()


