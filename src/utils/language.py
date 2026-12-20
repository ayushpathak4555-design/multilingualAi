
from langdetect import detect, DetectorFactory

from src.utils.logger import get_logger

DetectorFactory.seed = 0          
logger = get_logger(__name__)

DEFAULT_LANG = "en"


WHISPER_TO_MMS = {
    "en": "eng",  # English
    "hi": "hin",  # Hindi
    "bn": "ben",  # Bengali
    "ta": "tam",  # Tamil
    "te": "tel",  # Telugu
    "as": "asm",  # Assamese
    "gu": "guj",  # Gujarati
    "kn": "kan",  # Kannada
    "ml": "mal",  # Malayalam
    "mr": "mar",  # Marathi
    "or": "ory",  # Odia
    "pa": "pan",  # Punjabi
    "ar": "ara",  # Arabic
    "de": "deu",  # German
    "es": "spa",  # Spanish
    "fr": "fra",  # French
    "it": "ita",  # Italian
    "ja": "jpn",  # Japanese
    "ko": "kor",  # Korean
    "pt": "por",  # Portuguese
    "ru": "rus",  # Russian
    "tr": "tur",  # Turkish
    "uk": "ukr",  # Ukrainian
    "vi": "vie",  # Vietnamese
    "zh": "cmn",  # Mandarin Chinese
    "id": "ind",  # Indonesian
    "ms": "zlm",  # Malay
    "th": "tha",  # Thai
    "ur": "urd-script_arabic",  # Urdu (Arabic script)
}


LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "bn": "Bengali",
    "ta": "Tamil",
    "te": "Telugu",
    "as": "Assamese",
    "gu": "Gujarati",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "or": "Odia",
    "pa": "Punjabi",
    "ur": "Urdu",
    "sa": "Sanskrit",
    "sd": "Sindhi",
    "ne": "Nepali",
    "ks": "Kashmiri",
    "ar": "Arabic",
    "de": "German",
    "es": "Spanish",
    "fr": "French",
    "it": "Italian",
    "ja": "Japanese",
    "ko": "Korean",
    "pt": "Portuguese",
    "ru": "Russian",
    "tr": "Turkish",
    "uk": "Ukrainian",
    "vi": "Vietnamese",
    "zh": "Chinese (Mandarin)",
    "id": "Indonesian",
    "ms": "Malay",
    "th": "Thai",
    "nl": "Dutch",
    "pl": "Polish",
    "sv": "Swedish",
    "fi": "Finnish",
    "da": "Danish",
    "el": "Greek",
    "he": "Hebrew",
    "fa": "Persian",
    "ro": "Romanian",
    "hu": "Hungarian",
    "cs": "Czech",
    "sk": "Slovak",
    "bg": "Bulgarian",
    "hr": "Croatian",
    "sr": "Serbian",
    "sw": "Swahili",
    "af": "Afrikaans",
}


SCRIPT_RANGES = {
    "or": (0x0B00, 0x0B7F),  # Odia
    "pa": (0x0A00, 0x0A7F),  # Gurmukhi (Punjabi)
    "gu": (0x0A80, 0x0AFF),  # Gujarati
    "ta": (0x0B80, 0x0BFF),  # Tamil
    "te": (0x0C00, 0x0C7F),  # Telugu
    "kn": (0x0C80, 0x0CFF),  # Kannada
    "ml": (0x0D00, 0x0D7F),  # Malayalam
}


def normalize_lang_code(code: str) -> str:
    
    return code.lower().split("-")[0]


def detect_by_script(text: str, threshold: float = 0.3) -> str | None:
    
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return None
    for lang, (low, high) in SCRIPT_RANGES.items():
        count = sum(1 for ch in letters if low <= ord(ch) <= high)
        if count / len(letters) >= threshold:
            return lang
    return None



def detect_language(text: str) -> str:
   
    if not text or len(text.strip()) < 3:
        return DEFAULT_LANG

    lang = detect_by_script(text)          
    if lang:
        return lang

    try:
        return normalize_lang_code(detect(text))
    except Exception as e:
        logger.warning(f"Language detection failed: {e}")
        return DEFAULT_LANG


def to_mms_code(lang_code: str) -> str | None:
   
    return WHISPER_TO_MMS.get(normalize_lang_code(lang_code))


def get_language_name(lang_code: str) -> str:
    
    return LANGUAGE_NAMES.get(normalize_lang_code(lang_code), lang_code)


